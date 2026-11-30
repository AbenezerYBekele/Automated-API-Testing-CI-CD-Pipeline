
import requests
import pytest

BASE_URL = "https://jsonplaceholder.typicode.com"


def test_get_users():
    """Verify that the API returns a list of users."""

    response = requests.get(f"{BASE_URL}/users")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0


def test_get_single_user():
    """Verify that a single user has the expected fields."""

    response = requests.get(f"{BASE_URL}/users/1")

    assert response.status_code == 200

    user = response.json()

    assert user["id"] == 1
    assert "name" in user
    assert "email" in user


@pytest.mark.parametrize("user_id", [1, 2, 3, 4, 5])
def test_multiple_users(user_id):
    """Verify multiple user endpoints."""

    response = requests.get(f"{BASE_URL}/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_user_response_content_type():
    """Verify that the API returns JSON."""

    response = requests.get(f"{BASE_URL}/users/1")

    assert "application/json" in response.headers["Content-Type"]
