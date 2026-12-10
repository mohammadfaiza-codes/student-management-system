"""Student profile management (FR02)."""

import re

from sms.auth import require

ID_PATTERN = re.compile(r"^S\d{3,}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate(student_id, name, course, email):
    if not ID_PATTERN.match(student_id):
        raise ValueError("Student ID must look like S001")
    if not name.strip() or not course.strip():
        raise ValueError("Name and course are required")
    if not EMAIL_PATTERN.match(email):
        raise ValueError("Email address is not valid")


def add_student(conn, user, student_id, name, course, email, username=None):
    require(user, "manage_students")
    _validate(student_id, name, course, email)
    if get_student(conn, student_id):
        raise ValueError(f"Student {student_id} already exists")
    conn.execute("INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                 (student_id, name.strip(), course.strip(), email.strip(), username))
    conn.commit()


def update_student(conn, user, student_id, **changes):
    require(user, "manage_students")
    current = get_student(conn, student_id)
    if current is None:
        raise ValueError(f"Student {student_id} not found")
    merged = {k: changes.get(k) or current[k] for k in ("name", "course", "email")}
    _validate(student_id, merged["name"], merged["course"], merged["email"])
    conn.execute("UPDATE students SET name = ?, course = ?, email = ? WHERE student_id = ?",
                 (merged["name"], merged["course"], merged["email"], student_id))
    conn.commit()


def get_student(conn, student_id):
    row = conn.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()
    return dict(row) if row else None


def list_students(conn, user):
    require(user, "view_students")
    return [dict(r) for r in conn.execute("SELECT * FROM students ORDER BY student_id")]
