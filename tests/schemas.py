"""JSON Schemas describing the API contract, plus a validation helper."""

from __future__ import annotations

from jsonschema import Draft202012Validator

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
_NON_EMPTY_STRING = {"type": "string", "minLength": 1}

USER_SCHEMA = {
    "type": "object",
    "required": ["id", "name", "username", "email", "address", "phone", "website", "company"],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "name": _NON_EMPTY_STRING,
        "username": _NON_EMPTY_STRING,
        "email": {"type": "string", "pattern": EMAIL_PATTERN},
        "address": {
            "type": "object",
            "required": ["street", "suite", "city", "zipcode", "geo"],
            "properties": {
                "street": _NON_EMPTY_STRING,
                "suite": _NON_EMPTY_STRING,
                "city": _NON_EMPTY_STRING,
                "zipcode": _NON_EMPTY_STRING,
                "geo": {
                    "type": "object",
                    "required": ["lat", "lng"],
                    "properties": {"lat": _NON_EMPTY_STRING, "lng": _NON_EMPTY_STRING},
                },
            },
        },
        "phone": _NON_EMPTY_STRING,
        "website": _NON_EMPTY_STRING,
        "company": {
            "type": "object",
            "required": ["name", "catchPhrase", "bs"],
            "properties": {
                "name": _NON_EMPTY_STRING,
                "catchPhrase": _NON_EMPTY_STRING,
                "bs": _NON_EMPTY_STRING,
            },
        },
    },
}

POST_SCHEMA = {
    "type": "object",
    "required": ["userId", "id", "title", "body"],
    "properties": {
        "userId": {"type": "integer", "minimum": 1},
        "id": {"type": "integer", "minimum": 1},
        "title": _NON_EMPTY_STRING,
        "body": _NON_EMPTY_STRING,
    },
}

COMMENT_SCHEMA = {
    "type": "object",
    "required": ["postId", "id", "name", "email", "body"],
    "properties": {
        "postId": {"type": "integer", "minimum": 1},
        "id": {"type": "integer", "minimum": 1},
        "name": _NON_EMPTY_STRING,
        "email": {"type": "string", "pattern": EMAIL_PATTERN},
        "body": _NON_EMPTY_STRING,
    },
}


def list_of(item_schema: dict) -> dict:
    return {"type": "array", "items": item_schema}


def assert_valid(instance, schema: dict) -> None:
    """Fail with *every* schema violation, not just the first one."""
    errors = sorted(
        Draft202012Validator(schema).iter_errors(instance),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    if errors:
        details = "\n".join(
            f"  - /{'/'.join(str(p) for p in e.absolute_path)}: {e.message}" for e in errors
        )
        raise AssertionError(f"{len(errors)} schema violation(s):\n{details}")
