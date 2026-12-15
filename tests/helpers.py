from jsonschema import Draft202012Validator, FormatChecker


def assert_matches(instance, schema):
    """Fail with every schema violation listed, not just the first."""
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))
    assert not errors, "\n".join(f"{list(e.path)}: {e.message}" for e in errors)


def assert_problem(response, status: int):
    """An RFC 9457 problem-details error with the given status."""
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["status"] == status


def error_fields(response) -> set[str]:
    """Lower-cased field names from a validation problem's `errors` object."""
    return {key.lower() for key in response.json().get("errors", {})}
