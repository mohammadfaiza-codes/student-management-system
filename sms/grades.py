"""Grade recording (FR03)."""

from sms.auth import require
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
