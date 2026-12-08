import os
import tempfile
import uuid

# The app reads settings at import time, so configure the test environment first.
_TEST_DATA_PATH = tempfile.mkdtemp(prefix="sop-tests-")
os.environ["SECRET"] = "test-secret-key-that-is-long-enough-1234"
os.environ["DEBUG"] = "0"
os.environ["IS_MULTITENANT"] = "1"
os.environ["DATA_PATH"] = _TEST_DATA_PATH
os.environ["STORAGE_PATH"] = os.path.join(_TEST_DATA_PATH, "storage")
os.environ["LOG_LEVEL"] = "ERROR"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_cookies(client):
    client.cookies.clear()
    yield
    client.cookies.clear()


def unique_email(prefix: str = "user") -> str:
    return f"{prefix}-{uuid.uuid4().hex}@example.com"


def register(client, email: str, company: str = "Test Co", password: str = "secret123"):
    return client.post(
        "/sop/register",
        json={
            "name": "Test User",
            "company": company,
            "email": email,
            "password": password,
        },
    )


def login(client, email: str, password: str = "secret123"):
    return client.post("/sop/login", json={"email": email, "password": password})


@pytest.fixture
def admin(client):
    email = unique_email("admin")
    assert register(client, email).json()["status"] == "success"
    assert login(client, email).json()["status"] == "success"
    return email
