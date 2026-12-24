"""Module reports and CSV export (FR05)."""

import csv

from sms.auth import require
from sms.grades import get_result, validate_module


def module_report(conn, user, module):
    """Build the summary report for one module.

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in lecturer or administrator.
        module (str): Module code, e.g. ``"CS101"``.

    Returns:
        dict: ``module``, ``students``, ``average``, ``passed``,
        ``pass_rate``, ``highest``, ``lowest`` and ``rows`` (one dict per
        student, highest mark first).

    Raises:
        AuthError: If the role cannot generate reports.
        ValueError: If the module code is invalid or has no grades.
    """
    require(user, "generate_report")
    module = validate_module(module)
    rows = [dict(r) for r in conn.execute(
        "SELECT g.student_id, s.name, g.mark FROM grades g "
        "JOIN students s USING (student_id) "
        "WHERE g.module = ? ORDER BY g.mark DESC", (module,))]
    if not rows:
        raise ValueError(f"No grades recorded for module {module}")
    marks = [row["mark"] for row in rows]
    passed = sum(get_result(mark) == "Pass" for mark in marks)
    return {
        "module": module,
        "students": len(rows),
        "average": round(sum(marks) / len(marks), 1),
        "passed": passed,
        "pass_rate": round(100 * passed / len(rows), 1),
        "highest": rows[0],
        "lowest": rows[-1],
        "rows": rows,
    }


def report_filename(report):
    """Return a safe file name for a report, e.g. ``report_CS101.csv``.

    The module code has already been checked by :func:`validate_module`,
    so it only contains letters and digits.
    """
    return f"report_{report['module']}.csv"


def export_report(report, path):
    """Save a report's rows to a CSV file.

    Args:
        report (dict): A report from :func:`module_report`.
        path (str): Where to write the CSV file.

    Returns:
        str: The path that was written.

    Raises:
        OSError: If the file cannot be written (e.g. no permission).
    """
    with open(path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["student_id", "name", "mark", "result"])
        for row in report["rows"]:
            writer.writerow([row["student_id"], row["name"], row["mark"],
                             get_result(row["mark"])])
    return path
