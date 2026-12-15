"""Task CRUD, status changes, filters, sorting and the project summary."""

from datetime import UTC, datetime, timedelta

import pytest

from helpers import assert_matches, assert_problem, error_fields
from schemas import TASK, paged

# The API decides "overdue" with the current UTC date.
TODAY = datetime.now(UTC).date()
PAST_DUE = (TODAY - timedelta(days=2)).isoformat()
NEXT_WEEK = (TODAY + timedelta(days=7)).isoformat()


def tasks_url(project, task_id=None):
    url = f"/api/projects/{project['id']}/tasks"
    return url if task_id is None else f"{url}/{task_id}"


def add_task(client, project, **fields):
    response = client.post(tasks_url(project), json={"title": "Task", **fields})
    assert response.status_code == 201, response.text
    return response.json()


def test_create_task_uses_defaults(alice, project):
    task = add_task(alice, project, title="Write the spec")

    assert_matches(task, TASK)
    assert task["status"] == "Todo" and task["priority"] == "Medium"
    assert task["projectId"] == project["id"]
    assert task["completedAt"] is None
    assert alice.get(f"/api/projects/{project['id']}").json()["taskCount"] == 1


def test_invalid_task_is_rejected(alice, project):
    response = alice.post(tasks_url(project), json={"title": "", "priority": "Urgent"})
    assert_problem(response, 400)
    assert error_fields(response)


def test_status_done_sets_completed_at_and_reopening_clears_it(alice, project):
    task = add_task(alice, project)

    done = alice.patch(tasks_url(project, task["id"]) + "/status", json={"status": "Done"})
    assert done.status_code == 200, done.text
    assert done.json()["completedAt"] is not None

    reopened = alice.patch(tasks_url(project, task["id"]) + "/status", json={"status": "InProgress"})
    assert reopened.json()["status"] == "InProgress"
    assert reopened.json()["completedAt"] is None


def test_past_due_open_task_is_overdue_but_done_task_is_not(alice, project):
    late = add_task(alice, project, title="Late", dueDate=PAST_DUE)
    finished = add_task(alice, project, title="Finished", dueDate=PAST_DUE, status="Done")
    on_time = add_task(alice, project, title="On time", dueDate=NEXT_WEEK)

    assert late["isOverdue"] is True
    assert finished["isOverdue"] is False
    assert on_time["isOverdue"] is False

    overdue = alice.get(tasks_url(project), params={"overdue": "true"}).json()
    assert [t["id"] for t in overdue["items"]] == [late["id"]]


def test_filter_by_status_and_priority(alice, project):
    add_task(alice, project, priority="High")
    target = add_task(alice, project, priority="High", status="Done")
    add_task(alice, project, priority="Low", status="Done")

    page = alice.get(tasks_url(project), params={"status": "Done", "priority": "High"}).json()
    assert_matches(page, paged(TASK))
    assert [t["id"] for t in page["items"]] == [target["id"]]


def test_sort_by_priority_descending(alice, project):
    for priority in ["Low", "High", "Medium"]:
        add_task(alice, project, title=priority, priority=priority)

    items = alice.get(tasks_url(project), params={"sort": "-priority"}).json()["items"]
    assert [t["priority"] for t in items] == ["High", "Medium", "Low"]


def test_search_matches_title_and_description(alice, project):
    by_title = add_task(alice, project, title="Fix login bug")
    by_description = add_task(alice, project, title="Chore", description="update LOGIN copy")
    add_task(alice, project, title="Unrelated")

    items = alice.get(tasks_url(project), params={"search": "login"}).json()["items"]
    assert {t["id"] for t in items} == {by_title["id"], by_description["id"]}


@pytest.mark.parametrize("sort", ["name", "priority;drop", "--title"])
def test_invalid_sort_is_rejected(alice, project, sort):
    assert_problem(alice.get(tasks_url(project), params={"sort": sort}), 400)


def test_update_and_delete_task(alice, project):
    task = add_task(alice, project)

    updated = alice.put(
        tasks_url(project, task["id"]),
        json={"title": "Renamed", "priority": "High", "status": "InProgress", "dueDate": NEXT_WEEK},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["title"] == "Renamed" and updated.json()["dueDate"] == NEXT_WEEK

    assert alice.delete(tasks_url(project, task["id"])).status_code == 204
    assert_problem(alice.get(tasks_url(project, task["id"])), 404)


def test_project_summary_counts(alice, project):
    add_task(alice, project, status="Todo")
    add_task(alice, project, status="InProgress", dueDate=PAST_DUE)
    add_task(alice, project, status="Done")
    add_task(alice, project, status="Done")

    summary = alice.get(f"/api/projects/{project['id']}/summary").json()
    assert summary == {
        "projectId": project["id"],
        "total": 4,
        "todo": 1,
        "inProgress": 1,
        "done": 2,
        "overdue": 1,
        "completionRate": 0.5,
    }


def test_deleting_a_project_deletes_its_tasks(alice):
    project = alice.post("/api/projects", json={"name": "Cascade check"}).json()
    task = add_task(alice, project)

    assert alice.delete(f"/api/projects/{project['id']}").status_code == 204
    assert_problem(alice.get(tasks_url(project, task["id"])), 404)
