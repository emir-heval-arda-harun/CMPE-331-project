# Code Coverage

Owner: Onur Alioğlu (CI/CD). Part of the Software Testing Report (task 4.1) and review item D "Code coverage" (#34).

## How it is measured
- Tool: [pytest-cov](https://pytest-cov.readthedocs.io/) (coverage.py). The settings are in `pyproject.toml` under `[tool.coverage.*]`: only the application package `campusevent` is measured, with **branch coverage**, so both sides of an `if` count.
- **CI runs it on every push and every pull request** (`.github/workflows/ci.yml`, job *Tests (pytest)*):
  - CI starts a throwaway **PostgreSQL 16** service and sets `TEST_DATABASE_URL`, so the database tests in `tests/db` run too. Without a database they would be skipped, and the repository code would look less tested than it is.
  - The coverage table is shown on the run page (*Summary*, "Code coverage").
  - The build artifact `test-and-coverage-reports` holds `coverage.xml` (for tools such as SonarQube), the HTML report `htmlcov/` (open `htmlcov/index.html`; covered and missed lines are coloured) and the JUnit file `pytest-report.xml`.

## Run it locally
```bash
pip install -r requirements-dev.txt
python -m pytest --cov --cov-report=term --cov-report=html
```
Set `TEST_DATABASE_URL` in your `.env` to include the database tests (see `docs/database/README.md`). The HTML report is written to `htmlcov/`. It is in `.gitignore`, so it is never committed.

## Final results (28.11.2026, CI run 46192370357 of `main` at `de957b6`)
The final numbers of the report, from the CI run of the last code change before the submission, after the report pull requests, the integration tests (#66) and #67 were merged ([run 46192370357](https://github.com/emir-heval-arda-harun/CMPE-331-project/actions/runs/46192370357)): **479 passed, 0 failed, 0 skipped** on PostgreSQL 16.16.

| Area | Line + branch coverage per file |
|---|---|
| Services | `auth.py` 95%, `events.py` 96%, `facilities.py` 100%, `notifications.py` 95%, `profiles.py` 90%; `app.py`, `models.py`, `security.py`, `exceptions.py` 100% |
| Data access (`repositories/`) | `db.py` 79%, `event_repository.py` 95%, `facility_repository.py` 97%, `user_repository.py` 97%, all others 100% |
| Web UI (`web/`) | `__init__.py` 99%, `auth_routes.py` 96%, the other 5 files 100% |
| **Total** (2048 statements, 344 branches; 44 statements missed, 14 branches partial) | **97%** |

The table per file with the missed lines is in the [opening section](../../testing/README.md#4-results).

## Earlier results (23.11.2026, `main` with task 3.4 + this pull request)
Measured with the same command as CI, on a local PostgreSQL 16: **397 passed, 0 failed**.

| Area | Line + branch coverage per file |
|---|---|
| Services | `auth.py` 96%, `events.py` 96%, `facilities.py` 100%, `profiles.py` 90% |
| Data access (`repositories/`) | `db.py` 79%, all others 95–100% |
| Web UI (`web/`) | 92–100% |
| **Total** (1903 statements, 316 branches) | **97%** |

Without the database (`tests/db` skipped: 329 passed, 68 skipped), the total is **89%**. The repositories drop to 48–79% in that case, which is why CI runs a PostgreSQL service.

**How to read the numbers:**
- Coverage only shows which code ran during the tests. It does not show that the results were checked. That is what the requirement tests are for: each test file is named after its use case (`tests/test_uc01_...` to `test_uc12_...`).
- `db.py` (79%): the missed lines read `DATABASE_URL` from the environment, which the tests never do on purpose (they use `TEST_DATABASE_URL`), so they cannot write to a real database.
- The traceability matrix (requirement → test → code) for the Testing Report builds on these per-file numbers.
- Earlier snapshot (21.11.2026, before task 3.4): 327 passed, 36 failed (`EventService` skeleton), 97% of 1567 statements.
