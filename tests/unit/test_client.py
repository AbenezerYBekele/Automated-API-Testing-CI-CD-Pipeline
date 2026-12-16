"""Offline tests for the shared HTTP client (HTTP is mocked with `responses`)."""

import pytest
import requests
import responses

from tests.client import DEFAULT_TIMEOUT, ApiClient

BASE = "https://api.example.test"


@pytest.fixture
def client():
    with ApiClient(BASE) as c:
        yield c


@responses.activate
def test_relative_paths_are_joined_to_base_url(client):
    responses.get(f"{BASE}/users/1", json={"id": 1})

    assert client.get("/users/1").json() == {"id": 1}
    assert client.get("users/1").status_code == 200


@responses.activate
def test_absolute_urls_are_left_untouched(client):
    responses.get("https://other.example.test/x", json={})

    assert client.get("https://other.example.test/x").status_code == 200


@responses.activate
def test_default_timeout_is_applied_to_every_request(client):
    responses.get(f"{BASE}/users", json=[])

    client.get("/users")

    assert responses.calls[0].request.req_kwargs["timeout"] == DEFAULT_TIMEOUT


@responses.activate
def test_explicit_timeout_overrides_default(client):
    responses.get(f"{BASE}/users", json=[])

    client.get("/users", timeout=1)

    assert responses.calls[0].request.req_kwargs["timeout"] == 1


def test_trailing_slash_in_base_url_is_normalised():
    assert ApiClient(f"{BASE}/").base_url == BASE


def test_retries_are_limited_to_idempotent_methods():
    retry = ApiClient(BASE, retries=3).get_adapter(BASE).max_retries

    assert retry.total == 3
    assert "GET" in retry.allowed_methods
    for unsafe in ("POST", "PUT", "PATCH", "DELETE"):
        assert unsafe not in retry.allowed_methods
    assert 503 in retry.status_forcelist


@responses.activate
def test_http_errors_are_returned_not_raised(client):
    responses.get(f"{BASE}/users/999", status=404, json={})

    assert client.get("/users/999").status_code == 404


@responses.activate
def test_network_failures_surface_as_exceptions(client):
    responses.get(f"{BASE}/users", body=requests.exceptions.ConnectTimeout("slow"))

    with pytest.raises(requests.exceptions.ConnectTimeout):
        client.get("/users")
