"""The auth endpoints are rate limited per IP to slow down password guessing.

Marked `rate_limit` so conftest runs it last: it uses up the auth quota on purpose.
"""

import pytest

from conftest import unique_email

# Comfortably above the AuthPermitLimit the CI workflow starts the API with.
MAX_ATTEMPTS = 60


@pytest.mark.rate_limit
def test_auth_endpoints_return_429_with_retry_after(anon):
    body = {"email": unique_email("guess"), "password": "Wrong-passw0rd"}
    for _ in range(MAX_ATTEMPTS):
        response = anon.post("/api/auth/login", json=body)
        if response.status_code == 429:
            break
        assert response.status_code == 401, response.text
    else:
        pytest.fail(f"no 429 after {MAX_ATTEMPTS} login attempts")

    assert int(response.headers["Retry-After"]) > 0
