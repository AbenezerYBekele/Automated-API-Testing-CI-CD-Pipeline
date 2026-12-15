# TaskFlow API Test Pipeline

[![API tests](https://github.com/AbenezerYBekele/Automated-API-Testing-CI-CD-Pipeline/actions/workflows/api-tests.yml/badge.svg)](https://github.com/AbenezerYBekele/Automated-API-Testing-CI-CD-Pipeline/actions/workflows/api-tests.yml)

A black-box test suite for my [TaskFlow API](https://github.com/AbenezerYBekele/ASP.NET-Core) (ASP.NET Core 10), written in **Python with pytest and requests**. On every run GitHub Actions builds TaskFlow from its own repository, starts it in **Docker** with an empty database, waits for its health check, and tests it over real HTTP.

TaskFlow has its own in-process integration tests in C#. This suite checks the same API from the outside, the way a client sees it: through the published container, with real tokens and no access to the code.

**Stack:** Python 3.12 · pytest · requests · jsonschema · Docker · GitHub Actions · ruff

## What it tests

38 tests across five areas:

| Area | File | Checks |
|---|---|---|
| **Auth** | `test_auth.py` | Health check; 401 without a token or with a forged one; login returns bearer and refresh tokens; wrong password rejected; weak password rejected with a named error; refresh issues a new token |
| **Projects** | `test_projects.py` | CRUD with `201` + `Location`; field-level validation errors; case-insensitive duplicate names → `409`; search; paging and out-of-range page sizes |
| **Tasks** | `test_tasks.py` | Defaults; moving to Done sets `completedAt`, reopening clears it; overdue logic; filter by status and priority; sorting; search over title and description; invalid sort rejected; project summary counts; deleting a project deletes its tasks |
| **Data isolation** | `test_isolation.py` | A second user gets `404` for another user's projects and tasks, on reads and writes, and the owner's data is unchanged afterwards |
| **Rate limiting** | `test_rate_limiting.py` | The auth endpoints return `429` with a `Retry-After` header once the per-IP limit is used up (always runs last) |

Every success response is validated against a **JSON Schema** (`tests/schemas.py`), so a renamed or retyped field fails the build. Every error is checked as an **RFC 9457** problem-details response (`application/problem+json`).

## Pipeline

```mermaid
flowchart LR
    A[push / PR / weekly / manual] --> L[ruff lint + format]
    L --> B[checkout TaskFlow]
    B --> C[docker build]
    C --> D[docker run, fresh DB]
    D --> E[wait for /health]
    E --> F[pytest over HTTP]
    F --> G[JUnit + HTML report artifact]
    F -- on failure --> H[container logs]
```

* **Fresh state every run:** each run starts a new container, and each test creates its own users and projects with unique names, so tests don't depend on each other's data or on run order. The rate-limit test is the exception and is moved to the end on purpose.
* **Weekly scheduled run:** catches a change merged into TaskFlow that breaks its contract, even when this repo hasn't changed.
* **Manual runs** can target any TaskFlow branch, tag or commit (`taskflow_ref` input), e.g. to test a TaskFlow pull request before it merges.

## Run it locally

```bash
# 1. Start TaskFlow
git clone https://github.com/AbenezerYBekele/ASP.NET-Core.git taskflow
docker build -t taskflow-api taskflow
docker run -d --name taskflow -p 8080:8080 \
  -e RateLimiting__PermitLimit=1000 -e RateLimiting__AuthPermitLimit=30 taskflow-api

# The suite makes more calls per minute than the default rate limits allow,
# so both limits are raised; test_rate_limiting.py still checks the 429.

# 2. Run the tests
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest                                  # TASKFLOW_BASE_URL defaults to http://localhost:8080
pytest --html=reports/report.html --self-contained-html   # optional HTML report
```

Without Docker you can run TaskFlow with `dotnet run --project src/TaskFlow.Api` and set `TASKFLOW_BASE_URL` to the URL it prints.

## Layout

```text
tests/
├── conftest.py        # base URL, per-user fixtures, rate-limit tests run last
├── client.py          # requests wrapper: base URL, timeout, bearer token
├── schemas.py         # JSON Schemas for projects, tasks, pages and problems
├── helpers.py         # schema and problem-details assertions
├── test_auth.py
├── test_projects.py
├── test_tasks.py
├── test_isolation.py
└── test_rate_limiting.py
.github/workflows/api-tests.yml
```
