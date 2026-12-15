"""Shared fixtures for the TaskFlow API test suite.

The suite runs against a live TaskFlow API. Point it somewhere else with
TASKFLOW_BASE_URL (default http://localhost:8080).
"""

import os
import uuid

import pytest

from client import ApiClient

BASE_URL = os.environ.get("TASKFLOW_BASE_URL", "http://localhost:8080").rstrip("/")
PASSWORD = "Str0ng!Passw0rd"


def pytest_collection_modifyitems(items):
    """Run the rate-limit tests last: they use up the auth quota on purpose."""
    items.sort(key=lambda item: item.get_closest_marker("rate_limit") is not None)


def unique_email(prefix: str = "user") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:10]}@example.com"


def register_and_login(prefix: str) -> ApiClient:
    client = ApiClient(BASE_URL)
    email = unique_email(prefix)
    registered = client.post("/api/auth/register", json={"email": email, "password": PASSWORD})
    assert registered.status_code == 200, registered.text
    client.login(email, PASSWORD)
    client.email = email
    return client


@pytest.fixture(scope="session")
def anon() -> ApiClient:
    """A client with no token."""
    return ApiClient(BASE_URL)


@pytest.fixture(scope="session")
def alice() -> ApiClient:
    return register_and_login("alice")


@pytest.fixture(scope="session")
def bob() -> ApiClient:
    return register_and_login("bob")


@pytest.fixture
def project(alice):
    """A fresh project owned by alice, deleted after the test."""
    created = alice.post("/api/projects", json={"name": f"Project {uuid.uuid4().hex[:8]}"})
    assert created.status_code == 201, created.text
    body = created.json()
    yield body
    alice.delete(f"/api/projects/{body['id']}")
