import re
import uuid

from tests.conftest import login, register, unique_email


def sop_payload(
    title: str, content: str, public: bool = False, topics: list[str] | None = None
) -> dict:
    return {
        "title": title,
        "purpose": f"Purpose of {title}",
        "application": "Everyone",
        "topics": topics or ["IT"],
        "content": content,
        "quill": {"ops": [{"insert": content + "\n"}]},
        "public": public,
    }


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_redirects_browsers_to_sop_library(client):
    response = client.get("/", headers={"accept": "text/html"}, follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/sop/sops"


def test_root_keeps_plain_text_for_api_clients(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == "It works!"


def test_sqlite_runs_in_wal_mode(client):
    import sqlite3

    from app.config import settings

    client.get("/health")
    with sqlite3.connect(settings.DATA_PATH / "sop.db") as connection:
        mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
    assert mode.lower() == "wal"


def test_register_login_and_account_page(client):
    email = unique_email()
    response = register(client, email)
    assert response.json()["status"] == "success"

    response = login(client, email)
    assert response.json()["status"] == "success"
    assert client.cookies.get("token")

    page = client.get("/sop/my-account")
    assert page.status_code == 200
    assert email in page.text


def test_duplicate_email_is_rejected(client):
    email = unique_email()
    assert register(client, email).json()["status"] == "success"
    response = register(client, email)
    assert response.json()["status"] == "failed"
    assert response.json()["content"] == "Email is already registered"


def test_wrong_password_is_rejected(client):
    email = unique_email()
    register(client, email)
    response = login(client, email, password="wrong-password")
    assert response.json()["status"] == "failed"
    assert "token" not in client.cookies


def test_create_sop_and_search_with_fts(client, admin):
    marker = uuid.uuid4().hex
    title = f"Deploying zebra service {marker}"
    topic = f"Topic{marker[:8]}"
    payload = sop_payload(
        title, f"Run the deployment command for {marker}", topics=[topic]
    )

    response = client.post("/sop/add-sop", json=payload)
    body = response.json()
    assert body["status"] == "success"
    slug = body["content"]

    # Prefix search is handled by FTS5.
    listing = client.get(f"/sop/sops?search={marker[:12]}")
    assert listing.status_code == 200
    assert title in listing.text

    # Topic filtering uses the JSON topics column.
    assert f'href="/sop/view-sop/{slug}"' in client.get(f"/sop/sops?topic={topic}").text
    assert (
        f'href="/sop/view-sop/{slug}"' not in client.get("/sop/sops?topic=Finance").text
    )

    # A word only present in another SOP's content must not match.
    other = client.get("/sop/sops?search=nonexistenttermxyz")
    assert "No results for this query" in other.text

    detail = client.get(f"/sop/sop-json/{slug}").json()
    assert detail["status"] == "success"
    assert detail["content"]["title"] == title


def test_update_and_delete_sop(client, admin):
    marker = uuid.uuid4().hex
    created = client.post(
        "/sop/add-sop", json=sop_payload(f"Original {marker}", marker)
    ).json()
    slug = created["content"]

    updated = client.put(
        f"/sop/update-sop/{slug}",
        json=sop_payload(f"Updated {marker}", marker + " updated"),
    ).json()
    assert updated["status"] == "success"

    detail = client.get(f"/sop/sop-json/{slug}").json()
    assert detail["content"]["title"] == f"Updated {marker}"
    assert slug == detail["content"]["sop_id"]

    client.get(f"/sop/delete-sop/{slug}")
    missing = client.get(f"/sop/sop-json/{slug}").json()
    assert missing["status"] == "failed"


def test_search_is_saved_when_nothing_is_found(client, admin):
    term = "unfindable" + uuid.uuid4().hex[:8]
    client.get(f"/sop/sops?search={term}")

    account = client.get("/sop/my-account?activeTab=searches")
    assert term in account.text


def test_public_sop_visible_anonymously_but_private_is_not(client, admin):
    public_marker = uuid.uuid4().hex
    private_marker = uuid.uuid4().hex
    public_slug = client.post(
        "/sop/add-sop",
        json=sop_payload(f"Public {public_marker}", public_marker, public=True),
    ).json()["content"]
    private_slug = client.post(
        "/sop/add-sop",
        json=sop_payload(f"Private {private_marker}", private_marker),
    ).json()["content"]

    client.cookies.clear()

    assert client.get(f"/sop/view-sop/{public_slug}").status_code == 200
    response = client.get(f"/sop/view-sop/{private_slug}", follow_redirects=False)
    assert response.status_code == 302

    listing = client.get("/sop/sops")
    assert public_marker in listing.text
    assert private_marker not in listing.text


def test_anonymous_cannot_create_sop(client):
    response = client.post("/sop/add-sop", json=sop_payload("Nope", "nope"))
    assert response.status_code == 401
    assert response.json()["status"] == "failed"


def test_invite_flow_and_reader_permissions(client, admin):
    reader_email = unique_email("reader")
    invite = client.post(
        "/sop/add-new-user",
        json={"email": reader_email, "role": "Reader"},
    ).json()
    assert invite["status"] == "success"
    assert "invite_token=" in invite["content"]["url"]

    token = invite["content"]["url"].split("invite_token=")[1]

    client.cookies.clear()
    response = client.post(
        f"/sop/register?invite_token={token}",
        json={
            "name": "Reader User",
            "company": "Test Co",
            "email": reader_email,
            "password": "secret123",
        },
    ).json()
    assert response["status"] == "success"

    assert login(client, reader_email).json()["status"] == "success"
    response = client.post("/sop/add-sop", json=sop_payload("Reader SOP", "nope"))
    assert response.status_code == 403


def test_rating_a_sop(client, admin):
    marker = uuid.uuid4().hex
    slug = client.post(
        "/sop/add-sop", json=sop_payload(f"Rated {marker}", marker, public=True)
    ).json()["content"]

    response = client.post("/sop/rate-sop", json={"sop_id": slug, "rating": True})
    assert response.json()["status"] == "success"

    detail = client.get(f"/sop/sop-json/{slug}").json()
    assert detail["content"]["rating"] == 1


def test_private_images_need_login(client, admin):
    from pathlib import Path

    from app.config import settings

    public_image = f"{uuid.uuid4().hex}.png"
    private_image = f"{uuid.uuid4().hex}.png"
    image_dir = Path(settings.storage_path) / "sop"
    image_dir.mkdir(parents=True, exist_ok=True)
    (image_dir / public_image).write_bytes(b"fake-png")
    (image_dir / private_image).write_bytes(b"fake-png")

    def payload(title: str, image: str, public: bool) -> dict:
        return {
            "title": title,
            "purpose": "images",
            "application": "everyone",
            "topics": ["IT"],
            "content": title,
            "quill": {
                "ops": [
                    {"insert": title + "\n"},
                    {"insert": {"image": f"/sop/images/{image}"}},
                ]
            },
            "public": public,
        }

    marker = uuid.uuid4().hex
    client.post(
        "/sop/add-sop", json=payload(f"Public img {marker}", public_image, True)
    )
    client.post(
        "/sop/add-sop", json=payload(f"Private img {marker}", private_image, False)
    )

    client.cookies.clear()
    assert client.get(f"/sop/images/{public_image}").status_code == 200
    assert client.get(f"/sop/images/{private_image}").status_code == 404

    assert login(client, admin).json()["status"] == "success"
    assert client.get(f"/sop/images/{private_image}").status_code == 200


def test_admin_can_read_and_delete_contact_messages(client, admin):
    marker = uuid.uuid4().hex
    sent = client.post(
        "/sop/contact",
        json={"email": "visitor@example.com", "message": f"Question {marker}"},
    ).json()
    assert sent["status"] == "success"

    page = client.get("/sop/my-account?activeTab=messages")
    assert page.status_code == 200
    assert marker in page.text

    match = re.search(
        rf"Question {marker}.*?/sop/delete-admin-message/(\d+)", page.text, re.DOTALL
    )
    assert match is not None

    deleted = client.get(
        f"/sop/delete-admin-message/{match.group(1)}", follow_redirects=False
    )
    assert deleted.status_code == 302

    page = client.get("/sop/my-account?activeTab=messages")
    assert marker not in page.text


def test_logout_blacklists_the_token(client):
    email = unique_email()
    register(client, email)
    assert login(client, email).json()["status"] == "success"
    token = client.cookies.get("token")

    assert client.get("/sop/logout?as_json=true").json()["status"] == "success"

    # Re-using the blacklisted token must not authenticate.
    client.cookies.set("token", token)
    assert client.get("/sop/my-account").status_code == 401


def test_updating_a_sop_updates_the_fts_index(client, admin):
    old_marker = uuid.uuid4().hex
    new_marker = uuid.uuid4().hex
    slug = client.post(
        "/sop/add-sop", json=sop_payload(f"Indexed {old_marker}", old_marker)
    ).json()["content"]

    client.put(
        f"/sop/update-sop/{slug}",
        json=sop_payload(f"Indexed {new_marker}", new_marker),
    )

    assert (
        f"/sop/view-sop/{slug}"
        in client.get(f"/sop/sops?search={new_marker[:12]}").text
    )
    assert (
        f"/sop/view-sop/{slug}"
        not in client.get(f"/sop/sops?search={old_marker[:12]}").text
    )
