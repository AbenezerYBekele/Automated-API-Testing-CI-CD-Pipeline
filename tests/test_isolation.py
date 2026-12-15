"""One user can never see or change another user's data.

The API answers 404 (not 403) so it doesn't reveal that the id exists.
"""

import pytest

from helpers import assert_problem


@pytest.fixture
def alices_task(alice, project):
    response = alice.post(f"/api/projects/{project['id']}/tasks", json={"title": "Private"})
    assert response.status_code == 201
    return response.json()


def test_other_users_project_is_invisible(bob, project):
    assert_problem(bob.get(f"/api/projects/{project['id']}"), 404)
    assert_problem(bob.get(f"/api/projects/{project['id']}/summary"), 404)
    listed = bob.get("/api/projects", params={"pageSize": 100}).json()["items"]
    assert project["id"] not in {p["id"] for p in listed}


def test_other_user_cannot_change_or_delete_a_project(alice, bob, project):
    assert_problem(bob.put(f"/api/projects/{project['id']}", json={"name": "Hijacked"}), 404)
    assert_problem(bob.delete(f"/api/projects/{project['id']}"), 404)
    assert alice.get(f"/api/projects/{project['id']}").json()["name"] == project["name"]


def test_other_users_tasks_are_invisible_and_read_only(alice, bob, project, alices_task):
    base = f"/api/projects/{project['id']}/tasks"
    assert_problem(bob.get(base), 404)
    assert_problem(bob.get(f"{base}/{alices_task['id']}"), 404)
    assert_problem(bob.post(base, json={"title": "Injected"}), 404)
    assert_problem(bob.patch(f"{base}/{alices_task['id']}/status", json={"status": "Done"}), 404)
    assert_problem(bob.delete(f"{base}/{alices_task['id']}"), 404)

    assert alice.get(f"{base}/{alices_task['id']}").json()["status"] == "Todo"


def test_same_project_name_is_allowed_for_different_users(bob, project):
    response = bob.post("/api/projects", json={"name": project["name"]})
    assert response.status_code == 201, response.text
    bob.delete(f"/api/projects/{response.json()['id']}")
