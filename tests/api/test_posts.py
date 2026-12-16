"""Read and write (CRUD) tests for the /posts resource.

JSONPlaceholder fakes writes: it echoes the payload and returns a plausible
status code but does not persist anything. These tests therefore verify the
request/response contract, not durable state.
"""

import pytest

from tests.schemas import POST_SCHEMA, assert_valid, list_of

POST_COUNT = 100
NEW_POST = {"userId": 1, "title": "quality engineering", "body": "tests should fail loudly"}


@pytest.mark.smoke
def test_list_posts_returns_all_posts_matching_schema(api):
    response = api.get("/posts")

    assert response.status_code == 200
    assert_valid(
        response.json(), {**list_of(POST_SCHEMA), "minItems": POST_COUNT, "maxItems": POST_COUNT}
    )


@pytest.mark.regression
def test_get_post_by_id(api):
    response = api.get("/posts/1")

    assert response.status_code == 200
    post = response.json()
    assert_valid(post, POST_SCHEMA)
    assert (post["id"], post["userId"]) == (1, 1)


@pytest.mark.regression
def test_filter_posts_by_user(api):
    response = api.get("/posts", params={"userId": 1})

    assert response.status_code == 200
    posts = response.json()
    assert len(posts) == 10
    assert {p["userId"] for p in posts} == {1}


@pytest.mark.regression
def test_create_post_returns_201_and_echoes_payload(api):
    response = api.post("/posts", json=NEW_POST)

    assert response.status_code == 201
    created = response.json()
    assert_valid(created, POST_SCHEMA)
    assert created == {**NEW_POST, "id": POST_COUNT + 1}


@pytest.mark.regression
def test_replace_post_returns_updated_resource(api):
    response = api.put("/posts/1", json={**NEW_POST, "id": 1})

    assert response.status_code == 200
    assert response.json() == {**NEW_POST, "id": 1}


@pytest.mark.regression
def test_patch_post_changes_only_supplied_fields(api):
    original = api.get("/posts/1").json()

    response = api.patch("/posts/1", json={"title": "patched title"})

    assert response.status_code == 200
    patched = response.json()
    assert patched["title"] == "patched title"
    assert patched["body"] == original["body"]
    assert patched["userId"] == original["userId"]


@pytest.mark.regression
def test_delete_post_returns_200(api):
    response = api.delete("/posts/1")

    assert response.status_code == 200


@pytest.mark.negative
@pytest.mark.parametrize("post_id", ["0", "9999", "abc"])
def test_get_unknown_post_returns_404(api, post_id):
    response = api.get(f"/posts/{post_id}")

    assert response.status_code == 404


@pytest.mark.negative
def test_update_unknown_post_returns_error(api):
    response = api.put("/posts/9999", json=NEW_POST)

    assert response.status_code in (404, 500), "updating a missing resource must not succeed"
