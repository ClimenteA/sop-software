import os
import re
from datetime import timedelta

from sqlalchemy import delete, func, text, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.logging import log
from app.models import (
    Sop,
    SopOnCreateModel,
    SopRating,
    SopRatingOnPostModel,
    SopSearch,
    User,
    utcnow,
)
from app.responses import CustomResponse, State
from app.storage import save_image
from app.text import make_fts_query, make_slug_from_text, optimize_text_for_search

ITEMS_PER_PAGE = 20


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _visible_filter(user: User | None):
    if user is not None:
        return Sop.tenant_id == user.tenant_id
    return Sop.public.is_(True)


def _page_offset(page: int) -> int:
    try:
        page = abs(int(page))
    except (TypeError, ValueError):
        page = 1
    return (max(page, 1) - 1) * ITEMS_PER_PAGE


def _with_writers(statement):
    return statement.options(selectinload(Sop.writers))


def _sop_to_dict(
    sop: Sop,
    company: str = "",
    writer_names: list[str] | None = None,
) -> dict:
    names = writer_names if writer_names is not None else [w.name for w in sop.writers]
    return {
        "id": sop.id,
        "sop_id": sop.sop_id,
        "title": sop.title,
        "purpose": sop.purpose,
        "application": sop.application,
        "content": sop.content,
        "quill": sop.quill,
        "topics": sop.topics,
        "public": sop.public,
        "tenant_id": sop.tenant_id,
        "views": sop.views,
        "rating": sop.rating,
        "last_viewed_on": sop.last_viewed_on,
        "last_update_on": sop.last_update_on,
        "created_on": sop.created_on,
        "writers": names,
        "writer_names": names,
        "company": company,
    }


async def _enrich(session: AsyncSession, sops: list[Sop]) -> list[dict]:
    if not sops:
        return []

    tenant_ids = {sop.tenant_id for sop in sops}
    names_by_writer_id = {w.user_id: w.name for sop in sops for w in sop.writers}

    owners = (
        await session.exec(select(User).where(User.tenant_id.in_(tenant_ids)))
    ).all()
    companies: dict[str, str] = {}
    for owner in owners:
        companies.setdefault(owner.tenant_id, owner.company)

    return [
        _sop_to_dict(
            sop,
            company=companies.get(sop.tenant_id, ""),
            writer_names=[
                names_by_writer_id[w.user_id]
                for w in sop.writers
                if w.user_id in names_by_writer_id
            ],
        )
        for sop in sops
    ]


async def _process_quill_images(quill: dict) -> dict:
    ops = quill.get("ops") if isinstance(quill, dict) else None
    if not isinstance(ops, list):
        return quill

    for op in ops:
        if not isinstance(op, dict):
            continue
        insert = op.get("insert")
        if not isinstance(insert, dict):
            continue
        image = insert.get("image")
        if isinstance(image, str) and re.search("data:image/.*;base64", image):
            image_path = await run_in_threadpool(save_image, image, "sop")
            if image_path:
                insert["image"] = f"/sop/images/{os.path.basename(image_path)}"
    return quill


# ---------------------------------------------------------------------------
# Search archive
# ---------------------------------------------------------------------------


async def save_search(
    session: AsyncSession, search: str, tenant_id: str | None
) -> None:
    if not search or not tenant_id or len(search) < 3:
        return

    try:
        total = (
            await session.exec(
                select(func.count())
                .select_from(SopSearch)
                .where(SopSearch.tenant_id == tenant_id)
            )
        ).one()
        if total > 500_000:
            await session.exec(
                delete(SopSearch).where(
                    SopSearch.tenant_id == tenant_id,
                    SopSearch.searched_at < utcnow() - timedelta(days=90),
                )
            )

        statement = (
            sqlite_insert(SopSearch)
            .values(
                search=search,
                search_key=search.lower(),
                tenant_id=tenant_id,
                searched_at=utcnow(),
            )
            .on_conflict_do_nothing(index_elements=["search_key", "tenant_id"])
        )
        await session.exec(statement)
    except Exception as err:  # noqa: BLE001 - search archive must not break search  # pragma: no cover
        log.exception(err)


# ---------------------------------------------------------------------------
# Listing / searching
# ---------------------------------------------------------------------------


async def _search_ids(
    session: AsyncSession,
    query: str,
    tenant_id: str | None,
    topic: str | None,
    offset: int,
) -> list[int]:
    statement = text(
        """
        SELECT sops.id AS id
        FROM sop_fts
        JOIN sops ON sops.id = sop_fts.rowid
        WHERE sop_fts MATCH :query
          AND (
            (:tenant_id IS NOT NULL AND sops.tenant_id = :tenant_id)
            OR (:tenant_id IS NULL AND sops.public = 1)
          )
          AND (
            :topic IS NULL
            OR EXISTS (
                SELECT 1 FROM json_each(sops.topics) WHERE json_each.value = :topic
            )
          )
        ORDER BY bm25(sop_fts), sops.views DESC, sops.rating DESC
        LIMIT :limit OFFSET :offset
        """
    )
    result = await session.exec(
        statement,
        params={
            "query": query,
            "tenant_id": tenant_id,
            "topic": topic or None,
            "limit": ITEMS_PER_PAGE,
            "offset": offset,
        },
    )
    return [row.id for row in result]


async def get_sops(
    session: AsyncSession,
    page: int,
    search: str | None,
    topic: str | None,
    user: User | None,
) -> list[dict] | dict:
    tenant_id = user.tenant_id if user else None
    offset = _page_offset(page)

    if search:
        slug = make_slug_from_text(search)
        exact = (
            await session.exec(
                _with_writers(
                    select(Sop).where(Sop.sop_id == slug, _visible_filter(user))
                )
            )
        ).first()
        if exact:
            enriched = await _enrich(session, [exact])
            return enriched[0]

        fts_query = make_fts_query(search)
        sops: list[Sop] = []
        if fts_query:
            ids = await _search_ids(session, fts_query, tenant_id, topic, offset)
            if ids:
                found = (
                    await session.exec(
                        _with_writers(select(Sop).where(Sop.id.in_(ids)))
                    )
                ).all()
                by_id = {sop.id: sop for sop in found}
                sops = [by_id[sop_id] for sop_id in ids if sop_id in by_id]

        if not sops:
            await save_search(session, search, tenant_id)
            return []

        return await _enrich(session, sops)

    statement = _with_writers(select(Sop).where(_visible_filter(user)))
    if topic:
        statement = statement.where(
            text(
                "EXISTS (SELECT 1 FROM json_each(sops.topics) "
                "WHERE json_each.value = :topic)"
            ).bindparams(topic=topic)
        )

    statement = (
        statement.order_by(Sop.views.desc(), Sop.rating.desc())
        .offset(offset)
        .limit(ITEMS_PER_PAGE)
    )
    return await _enrich(session, list((await session.exec(statement)).all()))


async def get_topics(session: AsyncSession, tenant_id: str | None) -> list[str]:
    statement = text(
        """
        SELECT DISTINCT json_each.value AS topic
        FROM sops, json_each(sops.topics)
        WHERE (:tenant_id IS NOT NULL AND sops.tenant_id = :tenant_id)
           OR (:tenant_id IS NULL AND sops.public = 1)
        ORDER BY topic
        """
    )
    result = await session.exec(statement, params={"tenant_id": tenant_id})
    return [row.topic for row in result]


async def get_titles(session: AsyncSession, tenant_id: str | None) -> list[str]:
    statement = select(Sop.title)
    if tenant_id:
        statement = statement.where(Sop.tenant_id == tenant_id)
    else:
        statement = statement.where(Sop.public.is_(True))
    result = await session.exec(statement.order_by(Sop.title))
    return list(result.all())


# ---------------------------------------------------------------------------
# Single SOP operations
# ---------------------------------------------------------------------------


async def get_sop_by_id(
    session: AsyncSession,
    sop_id: str,
    user: User | None,
    count_view: bool = False,
) -> dict | None:
    sop = (
        await session.exec(
            _with_writers(
                select(Sop).where(Sop.sop_id == sop_id, _visible_filter(user))
            )
        )
    ).first()
    if sop is None:
        return None

    if count_view:
        is_writer = user is not None and any(
            w.user_id == user.user_id for w in sop.writers
        )
        if not is_writer:
            now = utcnow()
            await session.exec(
                update(Sop)
                .where(Sop.id == sop.id)
                .values(views=Sop.views + 1, last_viewed_on=now)
            )
            sop.views += 1
            sop.last_viewed_on = now

    enriched = await _enrich(session, [sop])
    return enriched[0]


async def create_sop(
    session: AsyncSession, user: User, data: SopOnCreateModel
) -> CustomResponse:
    try:
        slug = make_slug_from_text(data.title)
        exists = (await session.exec(select(Sop.id).where(Sop.sop_id == slug))).first()
        if exists:
            return CustomResponse(
                status=State.FAILED,
                status_code=400,
                content=(
                    "This title already exists. Please modify current title "
                    "or update the other SOP."
                ),
            )

        sop = Sop(
            sop_id=slug,
            title=data.title.strip(),
            purpose=data.purpose.strip(),
            application=data.application.strip(),
            content=optimize_text_for_search(data.content),
            quill=await _process_quill_images(data.quill),
            topics=sorted({topic.strip() for topic in data.topics if topic.strip()}),
            public=data.public,
            tenant_id=user.tenant_id,
            writers=[user],
        )
        session.add(sop)
        await session.flush()
        return CustomResponse(status_code=201, content=slug)
    except Exception as err:  # noqa: BLE001 - API boundary, return a friendly error
        await session.rollback()
        log.exception(err)
        return CustomResponse(
            status=State.FAILED,
            status_code=400,
            content="Please make sure all fields are completed and try again",
        )


async def update_sop(
    session: AsyncSession, user: User, sop_id: str, data: SopOnCreateModel
) -> CustomResponse:
    try:
        sop = (
            await session.exec(
                _with_writers(
                    select(Sop).where(
                        Sop.sop_id == sop_id, Sop.tenant_id == user.tenant_id
                    )
                )
            )
        ).first()
        if sop is None:
            return CustomResponse(
                status=State.FAILED, status_code=404, content="This SOP doesn't exist"
            )

        if all(w.user_id != user.user_id for w in sop.writers):
            sop.writers.append(user)

        sop.title = data.title.strip()
        sop.purpose = data.purpose.strip()
        sop.application = data.application.strip()
        sop.content = optimize_text_for_search(data.content)
        sop.quill = await _process_quill_images(data.quill)
        sop.topics = sorted({topic.strip() for topic in data.topics if topic.strip()})
        sop.public = data.public
        sop.last_update_on = utcnow()
        session.add(sop)
        await session.flush()
        return CustomResponse(content=sop_id)
    except Exception as err:  # noqa: BLE001 - API boundary, return a friendly error
        await session.rollback()
        log.exception(err)
        return CustomResponse(
            status=State.FAILED,
            status_code=400,
            content="Please make sure all fields are completed and try again",
        )


async def delete_sop(session: AsyncSession, user: User, sop_id: str) -> CustomResponse:
    sop = (
        await session.exec(
            _with_writers(
                select(Sop).where(Sop.sop_id == sop_id, Sop.tenant_id == user.tenant_id)
            )
        )
    ).first()
    if sop is None:
        return CustomResponse(
            status=State.FAILED, status_code=404, content="This SOP doesn't exist"
        )

    if all(w.user_id != user.user_id for w in sop.writers):
        return CustomResponse(
            status=State.FAILED,
            status_code=403,
            content="Only one of the SOP writers can delete SOP",
        )

    await session.delete(sop)
    return CustomResponse(content=sop_id)


async def rate_sop(
    session: AsyncSession, user: User | None, rating: SopRatingOnPostModel
) -> CustomResponse:
    sop = (
        await session.exec(
            select(Sop).where(
                Sop.sop_id == rating.sop_id,
                _visible_filter(user),
            )
        )
    ).first()
    if sop is None:
        return CustomResponse(
            status=State.FAILED, status_code=404, content="This SOP doesn't exist"
        )

    value = 1 if rating.rating else -1
    delta = value

    if user is not None:
        existing = (
            await session.exec(
                select(SopRating).where(
                    SopRating.sop_id == sop.id, SopRating.user_id == user.user_id
                )
            )
        ).first()
        if existing:
            delta = value - existing.value
            existing.value = value
            existing.rated_on = utcnow()
            session.add(existing)
        else:
            session.add(SopRating(sop_id=sop.id, user_id=user.user_id, value=value))

    sop.rating += delta
    session.add(sop)
    return CustomResponse(content="Rating saved")


async def image_is_public(session: AsyncSession, image_name: str) -> bool:
    statement = (
        select(Sop.id)
        .where(Sop.public.is_(True))
        .where(text("sops.quill LIKE :pattern"))
        .limit(1)
    )
    result = await session.exec(
        statement, params={"pattern": f"%/sop/images/{image_name}%"}
    )
    return result.first() is not None


# ---------------------------------------------------------------------------
# Account statistics
# ---------------------------------------------------------------------------


async def get_count_stats(session: AsyncSession, tenant_id: str) -> dict:
    total_views = (
        await session.exec(
            select(func.coalesce(func.sum(Sop.views), 0)).where(
                Sop.tenant_id == tenant_id
            )
        )
    ).one()
    total_sops = (
        await session.exec(
            select(func.count()).select_from(Sop).where(Sop.tenant_id == tenant_id)
        )
    ).one()
    total_readers = (
        await session.exec(
            select(func.count())
            .select_from(User)
            .where(User.tenant_id == tenant_id, User.role == "reader")
        )
    ).one()
    total_writers = (
        await session.exec(
            select(func.count())
            .select_from(User)
            .where(User.tenant_id == tenant_id, User.role.in_(["sme", "admin"]))
        )
    ).one()

    return {
        "total_views": total_views,
        "total_sops": total_sops,
        "total_readers": total_readers,
        "total_writers": total_writers,
    }


async def get_user_sops(session: AsyncSession, user: User) -> list[dict]:
    statement = _with_writers(
        select(Sop).where(Sop.writers.any(User.user_id == user.user_id))
    )
    sops = list((await session.exec(statement)).all())
    return await _enrich(session, sops)


async def get_sops_to_improve(session: AsyncSession, tenant_id: str) -> list[dict]:
    statement = _with_writers(
        select(Sop)
        .where(Sop.tenant_id == tenant_id, Sop.rating < 0)
        .order_by(Sop.rating.asc())
        .limit(100)
    )
    sops = list((await session.exec(statement)).all())
    return await _enrich(session, sops)


async def get_searches(session: AsyncSession, tenant_id: str) -> list[SopSearch]:
    statement = (
        select(SopSearch)
        .where(SopSearch.tenant_id == tenant_id)
        .order_by(SopSearch.searched_at.desc())
        .limit(300)
    )
    return list((await session.exec(statement)).all())
