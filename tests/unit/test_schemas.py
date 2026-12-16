"""Prove the contract checks actually reject bad data.

These guard against the original weakness where a payload such as
``{"id": "garbage"}`` or null name/email still passed the suite.
"""

import copy

import pytest

from tests.schemas import COMMENT_SCHEMA, POST_SCHEMA, USER_SCHEMA, assert_valid, list_of

VALID_USER = {
    "id": 1,
    "name": "Leanne Graham",
    "username": "Bret",
    "email": "Sincere@april.biz",
    "address": {
        "street": "Kulas Light",
        "suite": "Apt. 556",
        "city": "Gwenborough",
        "zipcode": "92998-3874",
        "geo": {"lat": "-37.3159", "lng": "81.1496"},
    },
    "phone": "1-770-736-8031 x56442",
    "website": "hildegard.org",
    "company": {"name": "Romaguera-Crona", "catchPhrase": "Multi-layered", "bs": "harness"},
}
VALID_POST = {"userId": 1, "id": 1, "title": "t", "body": "b"}
VALID_COMMENT = {"postId": 1, "id": 1, "name": "n", "email": "a@b.co", "body": "b"}


def _mutate(base, path, value):
    data = copy.deepcopy(base)
    node = data
    for key in path[:-1]:
        node = node[key]
    if value is ...:
        del node[path[-1]]
    else:
        node[path[-1]] = value
    return data


@pytest.mark.parametrize(
    ("schema", "payload"),
    [(USER_SCHEMA, VALID_USER), (POST_SCHEMA, VALID_POST), (COMMENT_SCHEMA, VALID_COMMENT)],
)
def test_valid_payloads_pass(schema, payload):
    assert_valid(payload, schema)


@pytest.mark.parametrize(
    "mutant",
    [
        pytest.param(_mutate(VALID_USER, ["id"], "garbage"), id="id-wrong-type"),
        pytest.param(_mutate(VALID_USER, ["id"], 0), id="id-below-minimum"),
        pytest.param(_mutate(VALID_USER, ["name"], None), id="name-null"),
        pytest.param(_mutate(VALID_USER, ["email"], None), id="email-null"),
        pytest.param(_mutate(VALID_USER, ["email"], "not-an-email"), id="email-malformed"),
        pytest.param(_mutate(VALID_USER, ["email"], ...), id="email-missing"),
        pytest.param(_mutate(VALID_USER, ["address", "geo"], ...), id="nested-geo-missing"),
        pytest.param(_mutate(VALID_USER, ["company", "name"], ""), id="nested-empty-string"),
        pytest.param({"id": "garbage"}, id="garbage-record"),
    ],
)
def test_malformed_user_is_rejected(mutant):
    with pytest.raises(AssertionError, match="schema violation"):
        assert_valid(mutant, USER_SCHEMA)


@pytest.mark.parametrize(
    ("schema", "mutant"),
    [
        (POST_SCHEMA, _mutate(VALID_POST, ["title"], 123)),
        (POST_SCHEMA, _mutate(VALID_POST, ["userId"], ...)),
        (COMMENT_SCHEMA, _mutate(VALID_COMMENT, ["email"], "nope")),
        (COMMENT_SCHEMA, _mutate(VALID_COMMENT, ["postId"], "1")),
    ],
)
def test_malformed_post_or_comment_is_rejected(schema, mutant):
    with pytest.raises(AssertionError):
        assert_valid(mutant, schema)


def test_list_schema_rejects_non_list_and_bad_items():
    schema = list_of(USER_SCHEMA)
    with pytest.raises(AssertionError):
        assert_valid({"not": "a list"}, schema)
    with pytest.raises(AssertionError):
        assert_valid([VALID_USER, {"id": "garbage"}], schema)


def test_validation_reports_every_violation_not_just_the_first():
    broken = _mutate(_mutate(VALID_USER, ["id"], "x"), ["email"], None)

    with pytest.raises(AssertionError) as exc:
        assert_valid(broken, USER_SCHEMA)

    message = str(exc.value)
    assert "2 schema violation(s)" in message
    assert "/id" in message
    assert "/email" in message
