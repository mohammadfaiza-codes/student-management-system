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
Sprint 3 complete: all four core features work (login, profiles, grades, reports).

## Project structure
```
app.py          presentation layer (login + role menus)
sms/            application logic and data layer
tests/          unit tests
docs/           client brief, requirements, design, diagrams
```
