import os
import tempfile
import time
import unittest

from sms.auth import AuthError
from sms.grades import record_grade, view_own_results
from sms.reports import module_report, export_report
from sms.students import add_student
from tests.helpers import fresh_db, ADMIN, LECTURER, STUDENT


class TestGradesAndReports(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.addCleanup(self.conn.close)
        record_grade(self.conn, LECTURER, "S001", "cs101", 72)
        record_grade(self.conn, LECTURER, "S002", "CS101", 35)

    def test_mark_validation(self):                                 # FR03, NFR04
        for bad in (105, -1, "abc"):
            with self.assertRaises(ValueError):
                record_grade(self.conn, LECTURER, "S001", "CS102", bad)

    def test_student_sees_only_own_results(self):                   # FR04
        sid, results = view_own_results(self.conn, STUDENT)
        self.assertEqual(sid, "S001")
        self.assertEqual(results, [{"module": "CS101", "mark": 72.0, "result": "Pass"}])

    def test_student_cannot_record_grades(self):                    # FR06
        with self.assertRaises(AuthError):
            record_grade(self.conn, STUDENT, "S001", "CS101", 100)

    def test_module_report_and_export(self):                        # FR05
        report = module_report(self.conn, ADMIN, "cs101")
        self.assertEqual((report["students"], report["average"], report["pass_rate"]), (2, 53.5, 50.0))
        path = export_report(report, os.path.join(tempfile.mkdtemp(), "r.csv"))
        with open(path) as f:
            self.assertEqual(len(f.read().strip().splitlines()), 3)

    def test_report_on_1000_grades_under_2_seconds(self):           # NFR02
        for i in range(100, 1100):
            add_student(self.conn, ADMIN, f"S{i}", "N", "C", f"s{i}@college.example")
            record_grade(self.conn, LECTURER, f"S{i}", "CS200", i % 101)
        start = time.perf_counter()
        module_report(self.conn, LECTURER, "CS200")
        self.assertLess(time.perf_counter() - start, 2.0)
