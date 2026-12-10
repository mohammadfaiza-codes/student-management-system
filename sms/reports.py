"""Report generation (FR05)."""

import csv

from sms.auth import require
from sms.grades import PASS_MARK


def module_report(conn, user, module):
    require(user, "generate_report")
    rows = [dict(r) for r in conn.execute(
        "SELECT g.student_id, s.name, g.mark FROM grades g JOIN students s USING (student_id) "
        "WHERE g.module = ? ORDER BY g.mark DESC", (module.strip().upper(),))]
    if not rows:
        raise ValueError(f"No grades recorded for module {module}")
    marks = [r["mark"] for r in rows]
    passed = sum(m >= PASS_MARK for m in marks)
    return {
        "module": module.strip().upper(), "students": len(rows),
        "average": round(sum(marks) / len(marks), 1), "passed": passed,
        "pass_rate": round(100 * passed / len(rows), 1),
        "highest": rows[0], "lowest": rows[-1], "rows": rows,
    }


def export_report(report, path):
    """Save the report rows as a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["student_id", "name", "mark", "result"])
        for r in report["rows"]:
            writer.writerow([r["student_id"], r["name"], r["mark"],
                             "Pass" if r["mark"] >= PASS_MARK else "Fail"])
    return path
