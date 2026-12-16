# Automated API Testing with Python & PyTest

A Python REST API test framework built with **PyTest** and **Requests**, with schema (contract)
validation, offline unit tests, and a GitHub Actions CI pipeline. The target is the public
[JSONPlaceholder](https://jsonplaceholder.typicode.com/) API.

## Test strategy

| Layer | Location | Network | Purpose |
|---|---|---|---|
| **Unit** (`-m unit`) | `tests/unit/` | none | Verifies the framework itself: the HTTP client (base URL, timeout, retries) and that the JSON Schemas *reject* malformed data (mutation-style cases). |
| **Live** (`-m live`) | `tests/api/` | real API | Verifies the API: contract, known-value regression, CRUD and negative cases. |

Live tests are further tagged by intent:

| Marker | Meaning |
|---|---|
| `smoke` | Fast sanity checks that the API is up and basically correct |
| `regression` | Functional checks against JSONPlaceholder's static, known data |
| `negative` | Invalid IDs, missing resources, empty filters |

**What is covered:** `/users`, `/posts` (GET, POST, PUT, PATCH, DELETE) and `/comments`, including
filtering and nested resources, JSON schema validation of every response body, content type,
response-time threshold, and 404/error handling.

**Known limits:** JSONPlaceholder *fakes* writes (it echoes the payload and does not persist), so
write tests verify the request/response contract, not stored state. Live tests depend on a third-party
service; CI therefore runs the offline suite first and the live suite as a separate job.

## Project structure

```text
.
├── .github/workflows/python-tests.yml   # lint → unit (3.12, 3.13) → live
├── tests/
│   ├── client.py        # Session with base URL, default timeout, safe retries
│   ├── schemas.py       # JSON Schemas + assert_valid() (reports every violation)
│   ├── conftest.py      # fixtures (api, base_url) and automatic markers
│   ├── unit/            # offline tests
│   └── api/             # live API tests (users, posts, comments)
├── pytest.ini
├── requirements.txt     # pinned test dependencies
├── requirements-dev.txt # + ruff
└── ruff.toml
```

## Getting started

```bash
git clone https://github.com/AbenezerYBekele/Automated-API-Testing-CI-CD-Pipeline.git
cd Automated-API-Testing-CI-CD-Pipeline
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
```

### Running tests

```bash
pytest                       # everything
pytest -m unit               # offline only (no network needed)
pytest -m live               # real API only
pytest -m "smoke"            # quick health check
pytest -m "live and not negative"
```

HTML report:

```bash
pytest -m live --html=report.html --self-contained-html
```

### Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `https://jsonplaceholder.typicode.com` | Target another environment or a local mock |
| `REQUEST_TIMEOUT` | `10` | Per-request timeout in seconds |
| `MAX_RESPONSE_SECONDS` | `5` | Response-time threshold asserted by the live suite |

### Code quality

```bash
ruff check .
ruff format --check .
```

## Continuous Integration

`.github/workflows/python-tests.yml` runs on pushes and pull requests to `main`, nightly (to catch
upstream API drift), and on demand:

1. **lint**: `ruff check` and `ruff format --check`.
2. **unit**: offline tests on Python 3.12 and 3.13 with a coverage gate (≥ 90 % on the framework modules).
3. **live**: runs only after lint and unit pass; uploads an HTML report and JUnit XML as artifacts.

Pipeline hardening: least-privilege `permissions`, per-job `timeout-minutes`, pip caching,
superseded runs cancelled via `concurrency`, and pinned dependencies for reproducible builds.

## Possible next steps

- Add more resources (`/todos`, `/albums`, `/photos`) and pagination (`_page`, `_limit`) checks.
- Add SQL/database validation against a system with a real data store.
- Publish test trends (e.g. Allure) and add load/performance checks.

## Author

**Abenezer Y. Bekele**, [GitHub](https://github.com/AbenezerYBekele)
