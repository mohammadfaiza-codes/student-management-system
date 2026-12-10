import unittest

from sms.auth import AuthError
from sms.students import add_student, update_student, get_student, list_students
from tests.helpers import fresh_db, ADMIN, LECTURER


class TestStudents(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.addCleanup(self.conn.close)

    def test_admin_adds_and_updates_student(self):                  # FR02
        add_student(self.conn, ADMIN, "S010", "Test User", "BSc Computing", "t@college.example")
        update_student(self.conn, ADMIN, "S010", course="BSc Data Science")
        self.assertEqual(get_student(self.conn, "S010")["course"], "BSc Data Science")

    def test_invalid_profile_rejected(self):                        # NFR04
        with self.assertRaises(ValueError):
            add_student(self.conn, ADMIN, "X1", "A", "B", "not-an-email")
        with self.assertRaises(ValueError):
            add_student(self.conn, ADMIN, "S001", "Dup", "C", "d@college.example")   # duplicate ID

    def test_lecturer_cannot_manage_profiles(self):                 # FR06
        with self.assertRaises(AuthError):
            add_student(self.conn, LECTURER, "S011", "A", "B", "a@college.example")
        self.assertEqual(len(list_students(self.conn, LECTURER)), 3)
