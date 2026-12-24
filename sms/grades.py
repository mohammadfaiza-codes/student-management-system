"""Grade recording, validation and viewing (FR03, FR04, NFR04)."""

import math
import re

from sms.auth import AuthError, require
from sms.students import get_student

PASS_MARK = 40
MIN_MARK, MAX_MARK = 0, 100
# 2-6 letters then 2-4 digits, e.g. CS101 or MATH2001. Letters and digits
# only, so a module code is always safe to use in a file name.
MODULE_PATTERN = re.compile(r"^[A-Z]{2,6}[0-9]{2,4}$")


def get_result(mark):
    """Return ``"Pass"`` if the mark reaches the pass mark, else ``"Fail"``.

    This is the only place the pass/fail rule is written, so changing
    ``PASS_MARK`` updates results and reports together.

    Args:
        mark (float): A mark from 0 to 100.

    Returns:
        str: ``"Pass"`` or ``"Fail"``.
    """
    return "Pass" if mark >= PASS_MARK else "Fail"


def validate_module(code):
    """Clean and check a module code.

    Args:
        code (str): The code as typed, e.g. ``" cs101 "``.

    Returns:
        str: The code in upper case without spaces, e.g. ``"CS101"``.

    Raises:
        ValueError: If the code is blank or not like ``CS101``.
    """
    cleaned = (code or "").strip().upper()
    if not MODULE_PATTERN.match(cleaned):
        raise ValueError("Module code must look like CS101 "
                         "(letters then digits)")
    return cleaned


def validate_mark(mark):
    """Convert a mark to a float and check it is in range.

    Args:
        mark (str | int | float): The mark as typed or passed in.

    Returns:
        float: The mark.

    Raises:
        ValueError: If the mark is not a number from 0 to 100.
    """
    if isinstance(mark, bool):            # True would otherwise become 1.0
        raise ValueError("Mark must be a number")
    try:
        value = float(mark)
    except (TypeError, ValueError):
        raise ValueError("Mark must be a number") from None
    if math.isnan(value) or not MIN_MARK <= value <= MAX_MARK:
        raise ValueError(f"Mark must be between {MIN_MARK} and {MAX_MARK}")
    return value


def record_grade(conn, user, student_id, module, mark):
    """Record or correct a student's mark for a module (lecturers only).

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in user.
        student_id (str): An existing student ID, e.g. ``"S001"``.
        module (str): Module code, e.g. ``"CS101"``.
        mark (str | int | float): Mark from 0 to 100.

    Raises:
        AuthError: If the user is not a lecturer.
        ValueError: If the student, module code or mark is not valid.
    """
    require(user, "record_grade")
    if get_student(conn, student_id) is None:
        raise ValueError(f"Student {student_id} not found")
    module = validate_module(module)
    value = validate_mark(mark)
    conn.execute("INSERT OR REPLACE INTO grades VALUES (?, ?, ?, ?)",
                 (student_id, module, value, user["username"]))
    conn.commit()


def view_own_results(conn, user):
    """Return the logged-in student's own marks with Pass/Fail (FR04).

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in student.

    Returns:
        tuple[str, list[dict]]: The student ID and a list of
        ``{"module", "mark", "result"}`` dictionaries, sorted by module.

    Raises:
        AuthError: If the user is not a student or has no linked profile.
    """
    require(user, "view_own_results")
    row = conn.execute("SELECT student_id FROM students WHERE username = ?",
                       (user["username"],)).fetchone()
    if row is None:
        raise AuthError("No student profile is linked to this account")
    results = [dict(r) for r in conn.execute(
        "SELECT module, mark FROM grades WHERE student_id = ? "
        "ORDER BY module", (row["student_id"],))]
    for result in results:
        result["result"] = get_result(result["mark"])
    return row["student_id"], results
