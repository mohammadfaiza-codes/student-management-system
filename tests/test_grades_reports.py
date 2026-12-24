"""LO4 grade and report tests, converted to pytest (FR03-FR05, NFR02)."""

import csv
import time

import pytest

from sms.auth import AuthError
from sms.grades import record_grade, view_own_results
from sms.reports import export_report, module_report, report_filename
from sms.students import add_student


@pytest.fixture
def graded(conn, lecturer):
    """The demo database with two CS101 marks: 72 (pass) and 35 (fail)."""
    record_grade(conn, lecturer, "S001", "cs101", 72)
    record_grade(conn, lecturer, "S002", "CS101", 35)
    return conn


def test_student_sees_only_own_results(graded, student):         # FR04
    student_id, results = view_own_results(graded, student)
    assert student_id == "S001"
    assert results == [{"module": "CS101", "mark": 72.0, "result": "Pass"}]


def test_student_without_profile_is_told_clearly(conn, admin):
    from sms.auth import create_user
    create_user(conn, "s099", "Study@123", "student")
    with pytest.raises(AuthError, match="No student profile"):
        view_own_results(conn, {"username": "s099", "role": "student"})


def test_student_cannot_record_grades(graded, student):          # FR06
    with pytest.raises(AuthError):
        record_grade(graded, student, "S001", "CS101", 100)


def test_grade_for_unknown_student_is_rejected(conn, lecturer):
    with pytest.raises(ValueError, match="not found"):
        record_grade(conn, lecturer, "S999", "CS101", 50)


def test_correcting_a_mark_replaces_it(graded, lecturer):        # FR03
    record_grade(graded, lecturer, "S002", "CS101", 45)
    marks = graded.execute("SELECT mark FROM grades WHERE student_id = "
                           "'S002'").fetchall()
    assert [row["mark"] for row in marks] == [45.0]


def test_module_report_figures(graded, admin):                   # FR05
    report = module_report(graded, admin, "cs101")
    assert (report["students"], report["average"], report["passed"],
            report["pass_rate"]) == (2, 53.5, 1, 50.0)
    assert report["highest"]["name"] == "Aisha Rahman"
    assert report["lowest"]["name"] == "Omar Khalid"


def test_report_for_module_with_no_grades(conn, admin):
    with pytest.raises(ValueError, match="No grades"):
        module_report(conn, admin, "CS999")


def test_export_writes_one_row_per_student(graded, admin, tmp_path):
    report = module_report(graded, admin, "CS101")
    path = export_report(report, tmp_path / report_filename(report))
    with open(path, newline="", encoding="utf-8") as csv_file:
        rows = list(csv.reader(csv_file))
    assert rows[0] == ["student_id", "name", "mark", "result"]
    assert rows[1:] == [["S001", "Aisha Rahman", "72.0", "Pass"],
                        ["S002", "Omar Khalid", "35.0", "Fail"]]


def test_report_on_1000_grades_under_2_seconds(conn, admin, lecturer):
    for i in range(100, 1100):                                    # NFR02
        add_student(conn, admin, f"S{i}", "N", "C", f"s{i}@college.example")
        record_grade(conn, lecturer, f"S{i}", "CS200", i % 101)
    start = time.perf_counter()
    report = module_report(conn, lecturer, "CS200")
    assert time.perf_counter() - start < 2.0
    assert report["students"] == 1000
