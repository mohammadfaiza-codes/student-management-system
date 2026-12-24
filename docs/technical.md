# Technical Documentation: Student Management System

Version 2.0 (LO5). This document is for developers who need to install,
understand, change or test the system. For using the app, see
[user_guide.md](user_guide.md).

## 1. Architecture

The system has three layers. Each layer only talks to the one below it.

```
+-----------------------------+
| Presentation   app.py       |  login prompt, role menus, messages
+-----------------------------+
| Logic          sms/         |  auth, students, grades, reports
|                             |  every function checks permission first
+-----------------------------+
| Data           SQLite       |  database.py: connection + schema
+-----------------------------+
```

The diagram in [architecture.png](architecture.png) shows the same thing
graphically. Keeping the layers separate means the logic can be tested
without the menus. It also means a web or GUI front end could replace
`app.py` without changing `sms/`.

## 2. Modules

| Module | Responsibility | Main functions |
|---|---|---|
| `app.py` | Command-line interface. One function per menu action; the `MENUS` table maps each option to its label and function | `main`, `run_menu`, `handle`, `ask` |
| `sms/auth.py` | Password hashing, login, lockout, unlock, permissions | `login`, `require`, `create_user`, `unlock_account`, `list_locked_accounts` |
| `sms/students.py` | Student profiles and their validation | `add_student`, `update_student`, `get_student`, `list_students` |
| `sms/grades.py` | Marks, module codes and the pass/fail rule | `record_grade`, `view_own_results`, `get_result`, `validate_mark`, `validate_module` |
| `sms/reports.py` | Module statistics and CSV export | `module_report`, `export_report`, `report_filename` |
| `sms/database.py` | SQLite connection and schema | `get_connection`, `init_db` |
| `sms/seed.py` | Demo accounts and students for a new database | `seed_demo` |

Every public function has a docstring with Args, Returns and Raises
sections. The full reference is generated from the docstrings into
[api/](api/) with:

```bash
python -m pydoc -w app sms sms.auth sms.students sms.grades sms.reports \
    sms.database sms.seed && mv *.html docs/api/
```

## 3. Database schema

| Table | Columns | Rules |
|---|---|---|
| `users` | `username` (PK), `password_hash`, `salt`, `role`, `failed_attempts`, `locked` | `role` must be admin, lecturer or student |
| `students` | `student_id` (PK), `name`, `course`, `email`, `username` (FK, unique) | one profile per login account |
| `grades` | `student_id` (FK), `module`, `mark`, `recorded_by` (FK) | PK (`student_id`, `module`); `mark` between 0 and 100 |

Foreign keys are switched on for every connection (`PRAGMA foreign_keys`).
The database CHECK rules are a second safety net behind the Python
validation.

## 4. Configuration

All settings are named constants at the top of their module:

| Setting | Where | Default | Meaning |
|---|---|---|---|
| `PASS_MARK` | `sms/grades.py` | 40 | lowest passing mark; used for results and reports |
| `MIN_MARK`, `MAX_MARK` | `sms/grades.py` | 0, 100 | valid mark range |
| `MODULE_PATTERN` | `sms/grades.py` | 2-6 letters + 2-4 digits | valid module codes, e.g. CS101 |
| `ID_PATTERN` | `sms/students.py` | `S` + 3 or more digits | valid student IDs |
| `MAX_ATTEMPTS` | `sms/auth.py` | 3 | failed logins before lockout |
| `ITERATIONS` | `sms/auth.py` | 100,000 | PBKDF2 work factor |
| `DEFAULT_DB` | `app.py` | `sms.db` | database file (can be passed as an argument) |

No environment variables are needed.

## 5. Security design

- **Passwords** are stored only as PBKDF2-SHA256 hashes with a random
  16-byte salt per user, and compared with `hmac.compare_digest`.
- **Lockout:** three wrong passwords lock the account. Only an
  administrator can unlock it (menu option 5), which also resets the
  counter.
- **No username discovery:** wrong username and wrong password give the
  same message. An unknown username still runs one hash, so the response
  time does not reveal whether the account exists. Before LO5, unknown
  names were about 250 times faster to reject.
- **Permissions** are checked in the logic layer (`require`), not only by
  hiding menu options, so a new interface cannot bypass them.
- **SQL injection:** every query uses `?` parameters.
- **File names:** module codes are limited to letters and digits, so a
  report file name built from one cannot point to another folder.

## 6. Error handling

| Situation | Handled in | User sees |
|---|---|---|
| Invalid input (mark, ID, email, module) | logic layer raises `ValueError` | `Error: <reason>`, then the menu again |
| Action not allowed | `require` raises `AuthError` | `Error: Permission denied: ...` |
| Report file cannot be saved | `run_menu` catches `OSError` | `Error: could not save the file (...)` |
| Database cannot be opened | `main` catches `sqlite3.Error` | `Error: cannot open database ...`, exit code 1 |
| Ctrl+C or Ctrl+D | `main` catches `KeyboardInterrupt`/`EOFError` | `Goodbye.`, exit code 0 |

## 7. Testing

```bash
pip install -r requirements-dev.txt
python -m pytest                      # 83 tests
python -m coverage run -m pytest && python -m coverage report
```

| File | What it tests |
|---|---|
| `tests/conftest.py` | fixtures: in-memory database, one user per role |
| `tests/test_validation.py` | parametrised normal, boundary and invalid cases for marks, module codes and profiles |
| `tests/test_security.py` | lockout boundary, unlock, same message and similar timing for unknown users |
| `tests/test_auth.py`, `test_students.py`, `test_grades_reports.py` | the LO4 tests, converted to pytest, plus missing error paths |
| `tests/test_app_cli.py` | the menus with scripted input, error messages, Ctrl+C/EOF, and an end-to-end run |

Coverage is 100% of lines and branches (`if __name__ == "__main__":` is
excluded). CI fails if it drops below 90% (`pyproject.toml`).

## 8. Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request:

1. check out the code and set up Python (3.10, 3.11, 3.12, 3.13, 3.14)
2. install the development tools
3. run the tests with coverage and fail below 90%
4. check PEP 8 (`pycodestyle`) and unused names (`pyflakes`)
5. run the app on scripted input as a smoke test
6. upload the coverage report as a downloadable artifact

A red run blocks merging the pull request until it is fixed.

## 9. Known limitations and deferred improvements

- Single-user command-line app; SQLite is not designed for many people
  writing at once. A web version would need a server database.
- No password change or reset; demo passwords are in the README for
  testing only and must be changed before any real use.
- Grades cannot be deleted, only corrected.
- Reports are written to the current folder and replace an older report
  for the same module (raised in code review #6 and deferred: a
  timestamped file name is the planned fix).
- No audit log of who unlocked an account.
