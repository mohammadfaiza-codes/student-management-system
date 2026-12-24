# Student Management System

![CI](https://github.com/mohammadfaiza-codes/student-management-system/actions/workflows/ci.yml/badge.svg)

A command-line Python application that lets a college manage student
records. Administrators manage student profiles and unlock accounts,
lecturers record marks and produce module reports, and students see their
own results. Everyone signs in with a password; each role sees only the
menu options it is allowed to use.

Built for LO4 (planning and Git) and improved for LO5 (testing,
documentation, CI and code review).

## Features

| Feature | Who | Requirement |
|---|---|---|
| Secure login, salted PBKDF2 password hashes, lock after 3 failures | everyone | FR01, NFR01 |
| Add, update and list student profiles | admin | FR02 |
| Unlock locked accounts | admin | NFR01 |
| Record or correct a mark (0-100) for a module | lecturer | FR03 |
| View own marks with Pass/Fail (pass mark 40) | student | FR04 |
| Module report (average, pass rate, highest, lowest) saved as CSV | admin, lecturer | FR05 |
| Role-based menus; any other action is blocked | everyone | FR06 |

## Requirements

- Python 3.10 or newer
- Nothing else to run the app: it only uses the standard library
  (`sqlite3`, `hashlib`, `csv`)
- For development: `pytest`, `coverage`, `pycodestyle`, `pyflakes`
  (see `requirements-dev.txt`)

## Installation

```bash
git clone https://github.com/mohammadfaiza-codes/student-management-system.git
cd student-management-system
python --version            # 3.10 or newer
```

## Quick start

```bash
python app.py               # creates sms.db with demo data on first run
python app.py other.db      # use a different database file
```

Demo accounts (fictional test data):

| Username | Password | Role |
|---|---|---|
| admin | Admin@123 | admin |
| lecturer1 | Teach@123 | lecturer |
| s001 | Study@123 | student |

Example (lecturer):

```
=== Student Management System ===
Username: lecturer1
Password: *********
Welcome, lecturer1 (lecturer)

1. List students | 2. Record grade | 3. Module report | 0. Log out
Choose: 3
Module code: CS101

REPORT CS101: 2 students | average 55.0 | passed 1 (50.0%)
Highest: Aisha Rahman (72.0) | Lowest: Omar Khalid (38.0)
Saved report_CS101.csv
```

The full walkthrough for each role, with troubleshooting, is in
**[docs/user_guide.md](docs/user_guide.md)**.

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest                      # 83 tests
python -m coverage run -m pytest      # with coverage
python -m coverage report             # fails if coverage drops below 90%
python -m pycodestyle app.py sms tests
python -m pyflakes app.py sms tests
```

Tests cover normal, boundary and invalid cases for every rule, the login
security, and the command-line interface (with scripted input), plus one
end-to-end run of `app.py` as a real program.

## Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request: the tests
with coverage on Python 3.10 to 3.14, the style check and a smoke run of
the app. See the **Actions** tab.

## Documentation

| Document | For | Contents |
|---|---|---|
| [docs/user_guide.md](docs/user_guide.md) | users | Step-by-step use for each role, error messages, troubleshooting |
| [docs/technical.md](docs/technical.md) | developers | Architecture, modules, database schema, security, testing, CI, known limitations |
| [docs/api/](docs/api/) | developers | Function reference generated from the docstrings (`pydoc`) |
| [docs/requirements.md](docs/requirements.md) | everyone | Functional and non-functional requirements |
| [docs/peer_review.md](docs/peer_review.md) | developers | Code review feedback and how each point was resolved |
| [docs/quality_evaluation.md](docs/quality_evaluation.md) | assessors | Before vs after comparison of the LO5 improvements |

## Project structure

```
app.py                user interface: login and role menus
sms/                  application logic and data layer
  auth.py             login, lockout, unlock, permissions
  students.py         student profiles
  grades.py           marks, module codes, pass/fail rule
  reports.py          module reports and CSV export
  database.py         SQLite connection and schema
  seed.py             demo data
tests/                pytest suite (conftest.py holds the fixtures)
docs/                 user, technical and API documentation
.github/workflows/    CI pipeline
```

## Licence and data

Student coursework. All names, emails and passwords are fictional.
