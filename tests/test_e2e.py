import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]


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


@pytest.mark.e2e
def test_register_login_create_sop_and_search(page, server_url):
    email = f"e2e-{uuid.uuid4().hex}@example.com"
    topic = "IT"
    marker = uuid.uuid4().hex[:10]
    title = f"E2E zebra procedure {marker}"

    # Register
    page.goto(f"{server_url}/sop/register")
    page.locator('input[name="name"]').fill("E2E User")
    page.locator('input[name="company"]').fill("E2E Company")
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill("secret123")
    page.locator('input[name="confirmpassword"]').fill("secret123")
    page.locator('input[name="conditiiacceptate"]').check()
    page.get_by_role("button", name="Register").click()
    page.wait_for_url("**/sop/login")

    # Login
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill("secret123")
    page.get_by_role("button", name="Login").click()
    page.wait_for_url("**/sop/my-account")

    # Create a SOP
    page.goto(f"{server_url}/sop/add-sop")
    page.locator('input[placeholder*="short and concise title"]').fill(title)
    page.locator('textarea[placeholder*="Purpose of this SOP"]').fill(
        "Explain the purpose"
    )
    page.locator('textarea[placeholder*="To whom this SOP is addressed"]').fill(
        "Everyone"
    )
    topic_input = page.locator('input[placeholder="IT, Finance, etc"]')
    topic_input.fill(topic)
    topic_input.press("Enter")

    editor = page.locator("#text-editor .ql-editor")
    editor.click()
    page.keyboard.type(f"Run the zebra procedure with {marker}.")

    page.locator("#save").click()
    page.wait_for_url("**/sop/view-sop/**")
    assert page.get_by_role("heading", name=title).is_visible()

    # Search finds it through FTS
    page.goto(f"{server_url}/sop/sops")
    page.locator("#search").fill(marker)
    with page.expect_navigation():
        page.locator("#search").press("Enter")
    assert page.locator(f"text={title}").first.is_visible()
