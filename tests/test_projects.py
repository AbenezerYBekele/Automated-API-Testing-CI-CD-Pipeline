"""Project CRUD, validation, uniqueness, search and paging."""

import uuid

import pytest

from helpers import assert_matches, assert_problem, error_fields
from schemas import PROJECT, paged


def test_create_project_returns_201_with_location(alice):
    name = f"Launch {uuid.uuid4().hex[:8]}"
    response = alice.post("/api/projects", json={"name": name, "description": "Q1 launch plan"})

    assert response.status_code == 201, response.text
    body = response.json()
    assert_matches(body, PROJECT)
    assert body["name"] == name and body["taskCount"] == 0
    assert response.headers["Location"].endswith(f"/api/projects/{body['id']}")

    alice.delete(f"/api/projects/{body['id']}")


def test_get_project_by_id(alice, project):
    response = alice.get(f"/api/projects/{project['id']}")
    assert response.status_code == 200
    body = response.json()
    assert_matches(body, PROJECT)
    assert (body["id"], body["name"]) == (project["id"], project["name"])


@pytest.mark.parametrize(
    "payload",
    [{"name": ""}, {"name": "x" * 101}, {"description": "no name"}],
    ids=["empty-name", "name-too-long", "missing-name"],
)
def test_invalid_project_is_rejected_with_field_errors(alice, payload):
    response = alice.post("/api/projects", json=payload)
    assert_problem(response, 400)
    assert "name" in error_fields(response)


def test_duplicate_name_conflicts_ignoring_case(alice, project):
    response = alice.post("/api/projects", json={"name": project["name"].upper()})
    assert_problem(response, 409)


def test_update_project(alice, project):
    response = alice.put(
        f"/api/projects/{project['id']}",
        json={"name": project["name"] + " v2", "description": "updated"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert (body["name"], body["description"]) == (project["name"] + " v2", "updated")
    assert alice.get(f"/api/projects/{project['id']}").json()["description"] == "updated"


def test_delete_project_then_it_is_gone(alice):
    created = alice.post("/api/projects", json={"name": f"Temp {uuid.uuid4().hex[:8]}"}).json()

    assert alice.delete(f"/api/projects/{created['id']}").status_code == 204
    assert_problem(alice.get(f"/api/projects/{created['id']}"), 404)


def test_unknown_project_is_404(alice):
    assert_problem(alice.get("/api/projects/999999"), 404)


def test_search_and_paging(alice):
    tag = uuid.uuid4().hex[:8]
    ids = [alice.post("/api/projects", json={"name": f"Search {tag} {i}"}).json()["id"] for i in range(3)]
    try:
        response = alice.get("/api/projects", params={"search": tag.upper(), "pageSize": 2})
        assert response.status_code == 200
        page = response.json()
        assert_matches(page, paged(PROJECT))
        assert page["totalCount"] == 3 and page["totalPages"] == 2
        assert len(page["items"]) == 2

        second = alice.get("/api/projects", params={"search": tag, "pageSize": 2, "page": 2}).json()
        assert len(second["items"]) == 1
    finally:
        for project_id in ids:
            alice.delete(f"/api/projects/{project_id}")


@pytest.mark.parametrize("params", [{"pageSize": 0}, {"pageSize": 101}, {"page": 0}])
def test_out_of_range_paging_is_rejected(alice, params):
    assert_problem(alice.get("/api/projects", params=params), 400)
