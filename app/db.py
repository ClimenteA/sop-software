"""SQLite database setup.

The app uses a single SQLite file through SQLModel/SQLAlchemy with the
``aiosqlite`` driver. Every connection is configured for WAL mode, which is what
makes concurrent readers and a writer safe for a web app.
"""

from collections.abc import AsyncIterator

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import settings

engine = create_async_engine(
    settings.database_url,
    echo=False,
    connect_args={"timeout": 30},
)

SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@event.listens_for(engine.sync_engine, "connect")
def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.execute("PRAGMA temp_store=MEMORY")
    cursor.execute("PRAGMA cache_size=-64000")
    cursor.execute("PRAGMA mmap_size=268435456")
    cursor.close()


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: one transaction per request."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# Bump this whenever the FTS table definition or the indexed columns change.
FTS_SCHEMA_VERSION = 1

FTS_STATEMENTS = (
    "DROP TRIGGER IF EXISTS sops_fts_ai",
    "DROP TRIGGER IF EXISTS sops_fts_ad",
    "DROP TRIGGER IF EXISTS sops_fts_au",
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS sop_fts USING fts5(
        title,
        purpose,
        application,
        content,
        topics,
        content='sops',
        content_rowid='id',
        tokenize='unicode61 remove_diacritics 2'
    )
    """,
    """
    CREATE TRIGGER sops_fts_ai AFTER INSERT ON sops BEGIN
        INSERT INTO sop_fts(rowid, title, purpose, application, content, topics)
        VALUES (new.id, new.title, new.purpose, new.application, new.content, new.topics);
    END
    """,
    """
    CREATE TRIGGER sops_fts_ad AFTER DELETE ON sops BEGIN
        INSERT INTO sop_fts(sop_fts, rowid, title, purpose, application, content, topics)
        VALUES ('delete', old.id, old.title, old.purpose, old.application, old.content, old.topics);
    END
    """,
    """
    CREATE TRIGGER sops_fts_au AFTER UPDATE OF title, purpose, application, content, topics ON sops BEGIN
        INSERT INTO sop_fts(sop_fts, rowid, title, purpose, application, content, topics)
        VALUES ('delete', old.id, old.title, old.purpose, old.application, old.content, old.topics);
        INSERT INTO sop_fts(rowid, title, purpose, application, content, topics)
        VALUES (new.id, new.title, new.purpose, new.application, new.content, new.topics);
    END
    """,
)


async def init_db() -> None:
    """Create tables, FTS index/triggers and make sure the index is in sync."""
    settings.DATA_PATH.mkdir(parents=True, exist_ok=True)
    settings.storage_path.mkdir(parents=True, exist_ok=True)

    # Importing registers all table models on SQLModel.metadata.
    import app.models  # noqa: F401

    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
        await connection.execute(
            text(
                "CREATE TABLE IF NOT EXISTS app_meta ("
                "key TEXT PRIMARY KEY, value TEXT NOT NULL)"
            )
        )
        for statement in FTS_STATEMENTS:
            await connection.execute(text(statement))

        result = await connection.execute(
            text("SELECT value FROM app_meta WHERE key = 'fts_version'")
        )
        current_version = result.scalar_one_or_none()
        if current_version != str(FTS_SCHEMA_VERSION):
            await connection.execute(
                text("INSERT INTO sop_fts(sop_fts) VALUES ('rebuild')")
            )
            await connection.execute(
                text(
                    "INSERT INTO app_meta(key, value) VALUES ('fts_version', :version) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value"
                ),
                {"version": str(FTS_SCHEMA_VERSION)},
            )
