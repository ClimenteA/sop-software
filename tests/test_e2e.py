"""End-to-end browser tests for the SOP application.

Run with:
    make test-e2e                        # functional flows
    CAPTURE_SCREENSHOTS=1 make test-e2e   # also refresh readmepics/*.png

The suite starts one real server for the session and drives it with Playwright.
Each test registers its own tenant through the UI (the first user of a tenant
becomes its Admin), so tests stay independent of each other.
"""

import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import pytest
from faker import Faker
from playwright.sync_api import expect

PROJECT_ROOT = Path(__file__).resolve().parents[1]
README_PICS = PROJECT_ROOT / "readmepics"
AVATAR_FILE = PROJECT_ROOT / "public" / "img.png"
PASSWORD = "secret123"

fake = Faker()


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------
def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def server_url():
    port = _free_port()
    data_dir = tempfile.mkdtemp(prefix="sop-e2e-")
    env = {
        **os.environ,
        "DATA_PATH": data_dir,
        "STORAGE_PATH": os.path.join(data_dir, "storage"),
        "SECRET": "e2e-secret-key-that-is-long-enough-1234",
        "DEBUG": "0",
        "IS_MULTITENANT": "1",
        "LOG_LEVEL": "ERROR",
    }
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=PROJECT_ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(150):
            try:
                with urllib.request.urlopen(url + "/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("The test server did not start in time")

        yield url
    finally:
        process.terminate()
        process.wait(timeout=10)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def wait_for_alpine(page):
    """Alpine removes [x-cloak] once it initializes.

    Interacting with a form before that makes the browser submit it natively
    instead of going through the Alpine handler.
    """
    page.wait_for_function("() => !document.querySelector('[x-cloak]')")


def register(page, server_url, *, name, company, email, password=PASSWORD):
    page.goto(f"{server_url}/sop/register")
    wait_for_alpine(page)
    page.locator('input[name="name"]').fill(name)
    page.locator('input[name="company"]').fill(company)
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.locator('input[name="confirmpassword"]').fill(password)
    page.locator('input[name="conditiiacceptate"]').check()
    page.get_by_role("button", name="Register").click()
    page.wait_for_url("**/sop/login")


def login(page, server_url, email, password=PASSWORD):
    page.goto(f"{server_url}/sop/login")
    wait_for_alpine(page)
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Login").click()
    page.wait_for_url("**/sop/my-account")


def logout(page, server_url):
    page.goto(f"{server_url}/sop/logout")
    page.wait_for_url("**/sop/login")


def make_admin(page, server_url):
    """Register a fresh tenant (first user is its Admin) and log in."""
    admin = {
        "name": fake.name(),
        "company": fake.company(),
        "email": fake.unique.email(),
    }
    register(page, server_url, **admin)
    login(page, server_url, admin["email"])
    return admin


def invite(page, server_url, role, email=None):
    """As an admin, invite a user and return (email, invite_url)."""
    email = email or fake.unique.email()
    page.goto(f"{server_url}/sop/add-new-user")
    page.locator("#invite-email").fill(email)
    page.locator(f'input[type="radio"][value="{role}"]').check()
    with page.expect_response(
        lambda response: response.url.endswith("/sop/add-new-user")
        and response.request.method == "POST"
    ) as response_info:
        page.get_by_role("button", name=re.compile("invite link", re.IGNORECASE)).click()
    payload = response_info.value.json()
    assert payload["status"] == "success", payload
    return email, payload["content"]["url"]


def accept_invite(browser, server_url, invite_url, *, email, name):
    """Open an invite link in a fresh browser context and register."""
    context = browser.new_context()
    page = context.new_page()
    page.goto(invite_url)
    wait_for_alpine(page)
    expect(page.locator('input[name="email"]')).to_have_value(email)
    expect(page.locator('input[name="company"]')).to_be_disabled()
    page.locator('input[name="name"]').fill(name)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.locator('input[name="confirmpassword"]').fill(PASSWORD)
    page.locator('input[name="conditiiacceptate"]').check()
    page.get_by_role("button", name="Register").click()
    page.wait_for_url("**/sop/login")
    login(page, server_url, email)
    return context, page


def open_account_tab(page, server_url, label):
    page.goto(f"{server_url}/sop/my-account")
    page.locator("#tabs li").filter(has_text=label).locator("a").click()


def create_sop(
    page,
    server_url,
    *,
    title,
    purpose,
    application="Everyone",
    topics=("IT",),
    content="Do the thing.",
    public=False,
):
    page.goto(f"{server_url}/sop/add-sop")
    page.locator("#sop-title").fill(title)
    page.locator("#sop-purpose").fill(purpose)
    page.locator("#sop-application").fill(application)
    topic_input = page.locator("#sop-topic")
    for topic in topics:
        topic_input.fill(topic)
        topic_input.press("Enter")
    editor = page.locator("#text-editor .ql-editor")
    editor.click()
    page.keyboard.type(content)
    if public:
        page.locator("#public").click()
    page.locator("#save").click()
    page.wait_for_url("**/sop/view-sop/**")
    return page.url


def create_sop_via_api(
    page, server_url, title, *, topics=("IT",), public=False, content=None
):
    content = content or f"{title} procedure."
    payload = {
        "title": title,
        "purpose": f"Purpose of {title}",
        "application": "Everyone",
        "topics": list(topics),
        "content": content,
        "quill": {"ops": [{"insert": content + "\n"}]},
        "public": public,
    }
    response = page.request.post(f"{server_url}/sop/add-sop", data=payload)
    assert response.ok, response.text()
    return response.json()["content"]


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_root_redirect_and_public_pages(page, server_url):
    page.goto(server_url + "/")
    page.wait_for_url("**/sop/sops")
    expect(
        page.get_by_role("heading", name="Standard operating procedures")
    ).to_be_visible()

    public_pages = {
        "/sop/about": "About us",
        "/sop/contact": "Contact us",
        "/sop/cookies": "Cookie policy",
        "/sop/gdpr": "GDPR",
        "/sop/toc": "Terms and conditions",
        "/sop/increase-productivity-with-standard-operating-procedure-sop-software": (
            "Increase productivity"
        ),
    }
    for path, heading in public_pages.items():
        response = page.goto(server_url + path)
        assert response.ok, path
        expect(page.get_by_role("heading", name=re.compile(heading))).to_be_visible()

    # A missing SOP sends the visitor back to the library.
    page.goto(f"{server_url}/sop/view-sop/missing-{fake.uuid4()}")
    page.wait_for_url("**/sop/sops")


# ---------------------------------------------------------------------------
# Registration and login
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_validation_and_duplicate_email(page, server_url):
    email = fake.unique.email()

    page.goto(f"{server_url}/sop/register")
    page.locator('input[name="name"]').fill(fake.name())
    page.locator('input[name="company"]').fill(fake.company())
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.locator('input[name="confirmpassword"]').fill("different-password")
    page.locator('input[name="conditiiacceptate"]').check()
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Passwords are not the same").first).to_be_visible()

    page.locator('input[name="confirmpassword"]').fill(PASSWORD)
    page.get_by_role("button", name="Register").click()
    page.wait_for_url("**/sop/login")

    # The same email cannot be registered twice.
    page.goto(f"{server_url}/sop/register")
    page.locator('input[name="name"]').fill(fake.name())
    page.locator('input[name="company"]').fill(fake.company())
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.locator('input[name="confirmpassword"]').fill(PASSWORD)
    page.locator('input[name="conditiiacceptate"]').check()
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Email already registered")).to_be_visible()


@pytest.mark.e2e
def test_login_errors_account_update_and_delete(page, server_url):
    admin = make_admin(page, server_url)

    # Log out from the account page, then fail a login with a wrong password.
    page.get_by_role("link", name="Log out").click()
    page.wait_for_url("**/sop/login")
    page.locator('input[name="email"]').fill(admin["email"])
    page.locator('input[name="password"]').fill("wrong-password")
    page.get_by_role("button", name="Login").click()
    expect(
        page.get_by_text(re.compile("(Incorrect|Invalid) email or password")).first
    ).to_be_visible()

    # The right password logs in; a logged-in user is bounced from /login.
    page.locator('input[name="password"]').fill(PASSWORD)
    page.get_by_role("button", name="Login").click()
    page.wait_for_url("**/sop/my-account")
    page.goto(f"{server_url}/sop/login")
    page.wait_for_url("**/sop/my-account")

    # Update the avatar.
    page.goto(f"{server_url}/sop/update-account")
    page.set_input_files('input[name="avatar"]', str(AVATAR_FILE))
    page.get_by_role("button", name="Update account").click()
    page.wait_for_url("**/sop/my-account")
    expect(page.locator(".image.is-96x96 img")).to_have_attribute(
        "src", re.compile(r"^/sop/images/")
    )

    # The workspace owner cannot be deleted, so the action is not offered.
    page.goto(f"{server_url}/sop/my-account")
    expect(page.get_by_role("button", name="Delete account")).to_have_count(0)


@pytest.mark.e2e
def test_reader_can_delete_own_account(page, server_url):
    make_admin(page, server_url)
    reader_email, reader_invite = invite(page, server_url, "Reader")
    context, reader_page = accept_invite(
        page.context.browser, server_url, reader_invite, email=reader_email, name=fake.name()
    )
    try:
        reader_page.get_by_role("button", name="Delete account").click()
        reader_page.get_by_role("link", name="Yes, delete my account").click()
        reader_page.wait_for_url("**/sop/login")
        reader_page.locator('input[name="email"]').fill(reader_email)
        reader_page.locator('input[name="password"]').fill(PASSWORD)
        reader_page.get_by_role("button", name="Login").click()
        expect(
            reader_page.get_by_text(re.compile("(Incorrect|Invalid) email or password")).first
        ).to_be_visible()
    finally:
        context.close()


# ---------------------------------------------------------------------------
# Roles and user management
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_roles_invites_and_permissions(page, server_url):
    make_admin(page, server_url)
    reader_email, reader_invite = invite(page, server_url, "Reader")
    sme_email, sme_invite = invite(page, server_url, "SME")
    admin_email, admin_invite = invite(page, server_url, "Admin")

    browser = page.context.browser
    contexts = []
    try:
        reader_ctx, reader_page = accept_invite(
            browser, server_url, reader_invite, email=reader_email, name=fake.name()
        )
        contexts.append(reader_ctx)
        sme_ctx, sme_page = accept_invite(
            browser, server_url, sme_invite, email=sme_email, name=fake.name()
        )
        contexts.append(sme_ctx)
        admin_ctx, admin_page = accept_invite(
            browser, server_url, admin_invite, email=admin_email, name=fake.name()
        )
        contexts.append(admin_ctx)

        # Reader: can read, cannot write or manage users.
        expect(
            reader_page.locator(".app-navbar").get_by_role("link", name="New SOP")
        ).to_have_count(0)
        reader_page.goto(f"{server_url}/sop/add-sop")
        reader_page.wait_for_url("**/sop/my-account")
        reader_page.goto(f"{server_url}/sop/add-new-user")
        reader_page.wait_for_url("**/sop/my-account")

        # SME: can write SOPs, cannot manage users.
        expect(
            sme_page.locator(".app-navbar").get_by_role("link", name="New SOP")
        ).to_be_visible()
        sme_page.goto(f"{server_url}/sop/add-sop")
        expect(sme_page.locator("#sop-title")).to_be_visible()
        sme_page.goto(f"{server_url}/sop/add-new-user")
        sme_page.wait_for_url("**/sop/my-account")

        marker = fake.uuid4()[:8]
        sop_url = create_sop(
            sme_page,
            server_url,
            title=f"SME procedure {marker}",
            purpose="Written by an SME.",
            public=True,
        )

        # Admin (invited, not the owner): can manage users.
        admin_page.goto(f"{server_url}/sop/add-new-user")
        expect(admin_page.locator("#invite-email")).to_be_visible()
        open_account_tab(admin_page, server_url, "Users")
        expect(admin_page.locator("#users table")).to_be_visible()

        # Reader rates the SME's SOP.
        reader_page.goto(sop_url)
        reader_page.get_by_role("button", name="Yes, it helped").click()
        expect(reader_page.get_by_text("Thanks - your rating was saved.")).to_be_visible()

        # Admin removes the reader, who then cannot log in anymore.
        open_account_tab(admin_page, server_url, "Users")
        row = admin_page.locator("#users table tbody tr", has_text=reader_email)
        row.get_by_role("button", name="Delete").click()
        row.get_by_role("link", name="Yes, delete account").click()
        admin_page.wait_for_url(re.compile("/sop/my-account"))
        expect(
            admin_page.locator("#users table tbody tr", has_text=reader_email)
        ).to_have_count(0)

        reader_page.goto(f"{server_url}/sop/logout")
        reader_page.wait_for_url("**/sop/login")
        reader_page.locator('input[name="email"]').fill(reader_email)
        reader_page.locator('input[name="password"]').fill(PASSWORD)
        reader_page.get_by_role("button", name="Login").click()
        expect(
            reader_page.get_by_text(re.compile("(Incorrect|Invalid) email or password")).first
        ).to_be_visible()
    finally:
        for context in contexts:
            context.close()


# ---------------------------------------------------------------------------
# SOP lifecycle: create, search, filter, paginate, update, delete
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_sop_lifecycle_search_filters_and_pagination(page, server_url):
    make_admin(page, server_url)
    marker_a, marker_b = fake.uuid4()[:8], fake.uuid4()[:8]
    title_a = f"Finance procedure {marker_a}"
    title_b = f"IT procedure {marker_b}"

    create_sop(
        page,
        server_url,
        title=title_a,
        purpose="Finance work.",
        topics=("Finance",),
    )
    sop_b_url = create_sop(
        page,
        server_url,
        title=title_b,
        purpose="IT work.",
        topics=("IT",),
    )

    page.goto(f"{server_url}/sop/sops")
    expect(page.get_by_role("link", name=title_a)).to_be_visible()
    expect(page.get_by_role("link", name=title_b)).to_be_visible()

    # Full-text search.
    page.locator("#search").fill(marker_a)
    with page.expect_navigation():
        page.locator("#search").press("Enter")
    expect(page.get_by_role("link", name=title_a)).to_be_visible()
    expect(page.get_by_role("link", name=title_b)).to_have_count(0)

    # Topic filter.
    page.goto(f"{server_url}/sop/sops")
    page.get_by_role("link", name="Finance", exact=True).click()
    expect(page.get_by_role("link", name=title_a)).to_be_visible()
    expect(page.get_by_role("link", name=title_b)).to_have_count(0)
    page.get_by_role("link", name="Clear", exact=True).click()
    expect(page.get_by_role("link", name=title_b)).to_be_visible()

    # Update the SOP.
    updated_title = f"Updated {title_a}"
    page.get_by_role("link", name=title_a).click()
    updated_url = page.url
    page.goto(updated_url.replace("/view-sop/", "/update-sop/"))
    expect(page.locator("#sop-title")).to_have_value(title_a)
    page.locator("#sop-title").fill(updated_title)
    page.locator("#save").click()
    page.wait_for_url("**/sop/view-sop/**")
    expect(page.get_by_role("heading", name=updated_title)).to_be_visible()

    # Pagination: 21 SOPs in this tenant -> 20 on page one, 1 on page two.
    for index in range(19):
        create_sop_via_api(page, server_url, f"Paged procedure {index:02d} {marker_a}")
    page.goto(f"{server_url}/sop/sops")
    expect(page.locator(".sop-card")).to_have_count(20)
    next_link = page.get_by_role("link", name="Next page")
    expect(next_link).to_have_attribute("href", re.compile("page=2"))
    with page.expect_navigation():
        next_link.click()
    expect(page.locator(".sop-card")).to_have_count(1)

    # Delete the second SOP.
    page.goto(sop_b_url)
    page.get_by_role("button", name="Delete SOP").click()
    page.get_by_role("link", name="Yes, delete it").click()
    page.wait_for_url("**/sop/sops")
    page.goto(f"{server_url}/sop/sops?search={marker_b}")
    expect(page.get_by_text("No results for this query...")).to_be_visible()

    # My SOPs tab lists the updated SOP.
    open_account_tab(page, server_url, "My SOPs")
    expect(page.locator("#mysops")).to_contain_text(updated_title)

    # Search archive records searches that returned nothing.
    missing_term = f"missing-{fake.uuid4()}"
    page.goto(f"{server_url}/sop/sops")
    page.locator("#search").fill(missing_term)
    with page.expect_navigation():
        page.locator("#search").press("Enter")
    expect(page.get_by_text("No results for this query...")).to_be_visible()
    open_account_tab(page, server_url, "Search archive")
    expect(page.locator("#searches .tag", has_text=missing_term)).to_be_visible()


# ---------------------------------------------------------------------------
# Visibility and rating
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_public_private_visibility_and_rating(page, server_url):
    admin = make_admin(page, server_url)
    reader_email, reader_invite = invite(page, server_url, "Reader")

    public_url = create_sop(
        page,
        server_url,
        title=f"Public procedure {fake.uuid4()[:8]}",
        purpose="Visible to everyone.",
        public=True,
    )
    private_title = f"Private procedure {fake.uuid4()[:8]}"
    private_url = create_sop(
        page, server_url, title=private_title, purpose="Internal only."
    )

    logout(page, server_url)
    page.goto(public_url)
    expect(page.get_by_role("heading", name=re.compile("Public procedure"))).to_be_visible()
    page.goto(f"{server_url}/sop/sops")
    expect(page.get_by_role("link", name=re.compile("Public procedure"))).to_be_visible()
    expect(page.get_by_role("link", name=private_title)).to_have_count(0)
    page.goto(private_url)
    page.wait_for_url("**/sop/sops")

    # Log back in as the writer and make the private SOP public.
    login(page, server_url, admin["email"])
    page.goto(private_url.replace("/view-sop/", "/update-sop/"))
    expect(page.locator("#sop-title")).to_have_value(private_title)
    page.locator("#public").click()
    page.locator("#save").click()
    page.wait_for_url("**/sop/view-sop/**")

    logout(page, server_url)
    page.goto(f"{server_url}/sop/sops")
    expect(page.get_by_role("link", name=private_title)).to_be_visible()

    # A reader can rate a SOP.
    reader_context, reader_page = accept_invite(
        page.context.browser, server_url, reader_invite, email=reader_email, name=fake.name()
    )
    try:
        reader_page.goto(public_url)
        expect(reader_page.locator(".box", has_text="Was this procedure helpful?")).to_be_visible()
        reader_page.get_by_role("button", name="No, it needs work").click()
        expect(reader_page.get_by_text("Thanks - your rating was saved.")).to_be_visible()
    finally:
        reader_context.close()


# ---------------------------------------------------------------------------
# Contact form
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_contact_form(page, server_url):
    page.goto(f"{server_url}/sop/contact")
    page.locator("#contact-email").fill(fake.unique.email())
    page.locator("#contact-message").fill(fake.sentence())
    page.get_by_role("button", name="Send message").click()
    expect(
        page.get_by_text("Message sent. We will get back to you by email.")
    ).to_be_visible()


# ---------------------------------------------------------------------------
# README screenshots (opt-in)
# ---------------------------------------------------------------------------
@pytest.mark.e2e
@pytest.mark.skipif(
    not os.environ.get("CAPTURE_SCREENSHOTS"),
    reason="set CAPTURE_SCREENSHOTS=1 to refresh the README screenshots",
)
def test_capture_readme_screenshots(page, server_url):
    README_PICS.mkdir(exist_ok=True)
    page.set_viewport_size({"width": 1440, "height": 900})
    browser = page.context.browser

    def shot(target, name, *, full_page=False, element=None):
        path = str(README_PICS / name)
        if element is not None:
            target.locator(element).screenshot(path=path)
        else:
            target.screenshot(path=path, full_page=full_page)

    # Logged-out pages.
    page.goto(f"{server_url}/sop/login")
    shot(page, "login.png")
    page.goto(f"{server_url}/sop/register")
    shot(page, "create-account.png")

    # A curated tenant used for every screenshot.
    company = "Northwind Studio"
    admin_email = "alina@northwind.test"
    register(page, server_url, name="Alina Popescu", company=company, email=admin_email)
    login(page, server_url, admin_email)

    reader_email, reader_invite = invite(
        page, server_url, "Reader", email="marco@northwind.test"
    )
    invite(page, server_url, "SME", email="radu@northwind.test")

    reader_context, reader_page = accept_invite(
        browser, server_url, reader_invite, email=reader_email, name="Marco Ionescu"
    )
    reader_page.set_viewport_size({"width": 1440, "height": 900})
    try:
        invoice_url = create_sop(
            page,
            server_url,
            title="Invoice approval procedure",
            purpose="Make sure every invoice is checked and approved before it is paid.",
            application="Finance team and team leads",
            topics=("Finance", "Operations"),
            content=(
                "Open the invoice in the accounting tool.\n"
                "Check the vendor, the amount and the purchase order.\n"
                "Send it to the approver when everything matches.\n"
                "Archive the invoice after payment."
            ),
        )
        for title, topics, summary in [
            ("New employee onboarding", ("HR",), "Give every new colleague a consistent first week."),
            ("Password reset request", ("IT",), "Handle reset requests safely without sharing passwords."),
            ("Customer refund handling", ("Customer Service",), "Resolve refund requests the same way every time."),
            ("Weekly backup verification", ("Operations",), "Confirm backups are usable before you need them."),
        ]:
            create_sop_via_api(page, server_url, title, topics=topics, content=summary)

        page.goto(f"{server_url}/sop/sops")
        shot(page, "sop-list.png", full_page=True)

        # Reader view: rating box is visible for non-writers.
        reader_page.goto(invoice_url)
        shot(reader_page, "sop-view.png", full_page=True)
        shot(reader_page, "rate-sop.png", element=".box:has-text('Was this procedure helpful?')")

        # Writer view: update button in the sidebar.
        page.goto(invoice_url)
        shot(page, "update-sop-btn.png", element=".box a:has-text('Update SOP')")

        # Editor with a draft, not saved.
        page.goto(f"{server_url}/sop/add-sop")
        shot(page, "add-sop-btn.png", element=".app-navbar a.button.is-primary")
        page.locator("#sop-title").fill("Weekly backup verification")
        page.locator("#sop-purpose").fill("Confirm the backups are usable before you need them.")
        page.locator("#sop-application").fill("Operations team")
        topic_input = page.locator("#sop-topic")
        topic_input.fill("Operations")
        topic_input.press("Enter")
        editor = page.locator("#text-editor .ql-editor")
        editor.click()
        page.keyboard.type("Log in to the backup console.\nRestore last night's snapshot to a scratch folder.\nOpen two random files to confirm they are readable.")
        shot(page, "top-sop.png")
        shot(page, "text-editor.png", element=".box:has(#text-editor)")
        shot(page, "sop-buttons.png", element=".box:has(#save)")

        # Account page and tabs.
        page.goto(f"{server_url}/sop/my-account")
        shot(page, "account-page.png", element=".app-main .container > .box")
        open_account_tab(page, server_url, "Stats")
        shot(page, "stats.png")
        open_account_tab(page, server_url, "My SOPs")
        shot(page, "my-sops.png")

        missing_term = "quarterly okr template"
        page.goto(f"{server_url}/sop/sops")
        page.locator("#search").fill(missing_term)
        with page.expect_navigation():
            page.locator("#search").press("Enter")
        open_account_tab(page, server_url, "Search archive")
        shot(page, "unrelated-search.png")

        open_account_tab(page, server_url, "Users")
        shot(page, "add-users-tab.png")

        page.goto(f"{server_url}/sop/add-new-user")
        page.locator("#invite-email").fill("qa@northwind.test")
        page.locator('input[type="radio"][value="Admin"]').check()
        page.get_by_role("button", name=re.compile("invite link", re.IGNORECASE)).click()
        expect(page.get_by_text("qa@northwind.test")).to_be_visible()
        shot(page, "add-user-form.png")

        # Mobile library.
        state = page.context.storage_state()
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            storage_state=state,
        )
        mobile_page = mobile.new_page()
        mobile_page.goto(f"{server_url}/sop/sops")
        mobile_page.screenshot(path=str(README_PICS / "mobile-sops.png"))
        mobile.close()
    finally:
        reader_context.close()
