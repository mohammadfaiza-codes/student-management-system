"""LO4 student profile tests, converted to pytest (FR02, FR06, NFR04)."""

import pytest

from sms.auth import AuthError
from sms.students import (add_student, get_student, list_students,
                          update_student)


def test_admin_adds_and_updates_student(conn, admin):            # FR02
    add_student(conn, admin, "S010", "Test User", "BSc Computing",
                "t@college.example")
    update_student(conn, admin, "S010", course="BSc Data Science")
    assert get_student(conn, "S010")["course"] == "BSc Data Science"


def test_blank_update_keeps_current_values(conn, admin):
    update_student(conn, admin, "S001", course="", email="  ")
    assert get_student(conn, "S001")["course"] == "BSc Computing"


def test_updating_a_missing_student_is_an_error(conn, admin):
    with pytest.raises(ValueError, match="not found"):
        update_student(conn, admin, "S999", course="X")


def test_lecturer_cannot_manage_profiles(conn, lecturer):        # FR06
    with pytest.raises(AuthError):
        add_student(conn, lecturer, "S011", "A", "B", "a@college.example")
    assert len(list_students(conn, lecturer)) == 3
