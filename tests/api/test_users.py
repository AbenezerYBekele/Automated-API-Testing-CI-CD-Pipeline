"""Contract, regression and negative tests for the /users resource."""

import pytest

from tests.schemas import POST_SCHEMA, USER_SCHEMA, assert_valid, list_of

USER_COUNT = 10
USER_IDS = range(1, USER_COUNT + 1)


@pytest.mark.smoke
def test_list_users_returns_all_users_matching_schema(api):
    response = api.get("/users")

    assert response.status_code == 200
    users = response.json()
    assert_valid(users, {**list_of(USER_SCHEMA), "minItems": USER_COUNT, "maxItems": USER_COUNT})
    assert sorted(u["id"] for u in users) == list(USER_IDS), "ids must be unique and contiguous"


@pytest.mark.smoke
def test_list_users_content_type_is_json(api):
    response = api.get("/users")

    assert response.headers["Content-Type"].startswith("application/json")


@pytest.mark.smoke
def test_list_users_responds_within_threshold(api, max_response_seconds):
    response = api.get("/users")

    assert response.elapsed.total_seconds() < max_response_seconds


@pytest.mark.regression
@pytest.mark.parametrize("user_id", USER_IDS)
def test_get_user_by_id_matches_schema_and_requested_id(api, user_id):
    response = api.get(f"/users/{user_id}")

    assert response.status_code == 200
    user = response.json()
    assert_valid(user, USER_SCHEMA)
    assert user["id"] == user_id


@pytest.mark.regression
def test_get_user_1_has_known_values(api):
    """JSONPlaceholder data is static, so exact values are safe regression anchors."""
    user = api.get("/users/1").json()

    assert user["name"] == "Leanne Graham"
    assert user["username"] == "Bret"
    assert user["email"] == "Sincere@april.biz"
    assert user["address"]["city"] == "Gwenborough"
    assert user["company"]["name"] == "Romaguera-Crona"


@pytest.mark.regression
def test_filter_users_by_username(api):
    response = api.get("/users", params={"username": "Bret"})

    assert response.status_code == 200
    users = response.json()
    assert [u["id"] for u in users] == [1]


@pytest.mark.regression
def test_user_posts_nested_resource(api):
    response = api.get("/users/1/posts")

    assert response.status_code == 200
    posts = response.json()
    assert_valid(posts, {**list_of(POST_SCHEMA), "minItems": 1})
    assert {p["userId"] for p in posts} == {1}


@pytest.mark.negative
@pytest.mark.parametrize("user_id", ["0", "999", "-1", "abc", "1.5"])
def test_get_unknown_or_invalid_user_returns_404(api, user_id):
    response = api.get(f"/users/{user_id}")

    assert response.status_code == 404
    assert "id" not in response.json(), "an error response must not look like a user"


@pytest.mark.negative
def test_filter_users_with_no_match_returns_empty_list(api):
    response = api.get("/users", params={"username": "no-such-user-xyz"})

    assert response.status_code == 200
    assert response.json() == []
