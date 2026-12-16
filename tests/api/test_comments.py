"""Tests for the /comments resource and its relationship to posts."""

import pytest

from tests.schemas import COMMENT_SCHEMA, assert_valid, list_of

COMMENTS_PER_POST = 5


@pytest.mark.smoke
def test_list_comments_matches_schema(api):
    response = api.get("/comments")

    assert response.status_code == 200
    assert_valid(response.json(), {**list_of(COMMENT_SCHEMA), "minItems": 1})


@pytest.mark.regression
def test_filter_comments_by_post_id(api):
    response = api.get("/comments", params={"postId": 1})

    assert response.status_code == 200
    comments = response.json()
    assert_valid(
        comments,
        {**list_of(COMMENT_SCHEMA), "minItems": COMMENTS_PER_POST, "maxItems": COMMENTS_PER_POST},
    )
    assert {c["postId"] for c in comments} == {1}


@pytest.mark.regression
def test_nested_post_comments_equal_filtered_comments(api):
    nested = api.get("/posts/1/comments").json()
    filtered = api.get("/comments", params={"postId": 1}).json()

    assert nested == filtered


@pytest.mark.negative
def test_comments_for_unknown_post_is_empty(api):
    response = api.get("/comments", params={"postId": 9999})

    assert response.status_code == 200
    assert response.json() == []
