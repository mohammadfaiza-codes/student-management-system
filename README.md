# Student Management System

A layered Python prototype that lets a college manage student records:
secure login, student profiles, grade recording and viewing, and module reports.
LO4 mini-project: Software Solution Planning and Git Implementation.

## Features
- Project structure and planning documents
- Secure login with salted password hashing and account lockout
- Student profile management (administrators)
- Grade recording (lecturers) and results viewing (students)
- Module reports with CSV export

## Status
Sprint 3 complete: all four core features work (login, profiles, grades, reports). Try them with the demo accounts below.

## Demo accounts (fictional test data)
| Username  | Password  | Role     |
|-----------|-----------|----------|
| admin     | Admin@123 | admin    |
| lecturer1 | Teach@123 | lecturer |
| s001      | Study@123 | student  |

## How to run
```
python app.py                 # creates sms.db with demo data on first run
python -m unittest -v         # run all tests
```
Requires Python 3.8+ only (standard library: sqlite3, hashlib, csv).

## Project structure
```
app.py          presentation layer (login + role menus)
sms/            application logic and data layer
tests/          unit tests
docs/           client brief, requirements, design, diagrams
```
