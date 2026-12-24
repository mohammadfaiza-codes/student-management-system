"""Student profile management (FR02, NFR04)."""

import re

from sms.auth import require

ID_PATTERN = re.compile(r"^S\d{3,}$")                 # S001, S1234, ...
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PROFILE_FIELDS = ("name", "course", "email")


def _validate(student_id, name, course, email):
    """Check one student profile.

    Raises:
        ValueError: With a message saying which field is wrong.
    """
    if not ID_PATTERN.fullmatch(student_id):
        raise ValueError("Student ID must look like S001")
    if not name.strip() or not course.strip():
        raise ValueError("Name and course are required")
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Email address is not valid")


def add_student(conn, user, student_id, name, course, email,
                username=None):
    """Add a new student profile (administrators only).

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in user.
        student_id (str): New unique ID, e.g. ``"S010"``.
        name (str): Full name.
        course (str): Course title.
        email (str): Email address.
        username (str, optional): Login account to link to the profile.

    Raises:
        AuthError: If the user is not an administrator.
        ValueError: If a field is invalid or the ID already exists.
    """
    require(user, "manage_students")
    student_id, name = student_id.strip(), name.strip()
    course, email = course.strip(), email.strip()
    _validate(student_id, name, course, email)
    if get_student(conn, student_id):
        raise ValueError(f"Student {student_id} already exists")
    conn.execute("INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                 (student_id, name, course, email, username))
    conn.commit()


def update_student(conn, user, student_id, **changes):
    """Change a student's name, course and/or email (administrators).

    Blank or missing values keep the current value.

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in user.
        student_id (str): The student to change.
        **changes: Any of ``name``, ``course`` or ``email``.

    Raises:
        AuthError: If the user is not an administrator.
        ValueError: If the student does not exist or a value is invalid.
    """
    require(user, "manage_students")
    current = get_student(conn, student_id)
    if current is None:
        raise ValueError(f"Student {student_id} not found")
    merged = {field: (changes.get(field) or "").strip() or current[field]
              for field in PROFILE_FIELDS}
    _validate(student_id, merged["name"], merged["course"], merged["email"])
    conn.execute("UPDATE students SET name = ?, course = ?, email = ? "
                 "WHERE student_id = ?",
                 (merged["name"], merged["course"], merged["email"],
                  student_id))
    conn.commit()


def get_student(conn, student_id):
    """Return one student profile as a dict, or ``None`` if not found."""
    row = conn.execute("SELECT * FROM students WHERE student_id = ?",
                       (student_id,)).fetchone()
    return dict(row) if row else None


def list_students(conn, user):
    """Return all student profiles, sorted by ID (admins and lecturers).

    Raises:
        AuthError: If the role cannot view students.
    """
    require(user, "view_students")
    return [dict(row) for row in
            conn.execute("SELECT * FROM students ORDER BY student_id")]
