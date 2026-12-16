"""Shared fixtures and automatic marker assignment."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tests.client import DEFAULT_TIMEOUT, ApiClient

DEFAULT_BASE_URL = "https://jsonplaceholder.typicode.com"


def pytest_collection_modifyitems(items):
    """Tag tests by folder so `-m unit` / `-m live` work without per-test boilerplate."""
    for item in items:
        parts = Path(str(item.fspath)).parts
        if "unit" in parts:
            item.add_marker(pytest.mark.unit)
        elif "api" in parts:
            item.add_marker(pytest.mark.live)


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.environ.get("BASE_URL", DEFAULT_BASE_URL).rstrip("/")


@pytest.fixture(scope="session")
def max_response_seconds() -> float:
    return float(os.environ.get("MAX_RESPONSE_SECONDS", "5"))


@pytest.fixture(scope="session")
def api(base_url):
    """One pooled session for the whole run: base URL, timeout and retries built in."""
    timeout = float(os.environ.get("REQUEST_TIMEOUT", DEFAULT_TIMEOUT))
    with ApiClient(base_url, timeout=timeout) as client:
        yield client
