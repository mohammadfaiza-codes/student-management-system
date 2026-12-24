"""Grade recording and viewing (FR03, FR04)."""

from sms.auth import require, AuthError
from sms.students import get_student

PASS_MARK = 40


def record_grade(conn, user, student_id, module, mark):
    """Lecturers record (or correct) a mark from 0 to 100."""
    require(user, "record_grade")
    if get_student(conn, student_id) is None:
        raise ValueError(f"Student {student_id} not found")
    try:
        mark = float(mark)
    except (TypeError, ValueError):
        raise ValueError("Mark must be a number") from None
    if not 0 <= mark <= 100:
        raise ValueError("Mark must be between 0 and 100")
    conn.execute("INSERT OR REPLACE INTO grades VALUES (?, ?, ?, ?)",
                 (student_id, module.strip().upper(), mark, user["username"]))
    conn.commit()


def view_own_results(conn, user):
    """Students can only see their own results."""
    require(user, "view_own_results")
    row = conn.execute("SELECT student_id FROM students WHERE username = ?",
                       (user["username"],)).fetchone()
    if row is None:
        raise AuthError("No student profile is linked to this account")
    results = [dict(r) for r in conn.execute(
        "SELECT module, mark FROM grades WHERE student_id = ? ORDER BY module", (row["student_id"],))]
    for r in results:
        r["result"] = "Pass" if r["mark"] >= PASS_MARK else "Fail"
    return row["student_id"], results


def get_result(mark):
    raise NotImplementedError("planned in LO5")
