"""Normal, boundary and invalid cases for every validation rule (NFR04)."""

import math

import pytest

from sms.grades import get_result, record_grade
from sms.students import add_student, get_student, update_student


# --- Marks: FR03 -------------------------------------------------------------
@pytest.mark.parametrize("mark, stored", [
    (72, 72.0),        # normal
    ("65.5", 65.5),    # normal: typed as text in the menu
    (0, 0.0),          # boundary: lowest valid mark
    (100, 100.0),      # boundary: highest valid mark
])
def test_valid_marks_are_saved(conn, lecturer, mark, stored):
    record_grade(conn, lecturer, "S001", "CS101", mark)
    row = conn.execute("SELECT mark FROM grades").fetchone()
    assert row["mark"] == stored


@pytest.mark.parametrize("mark", [
    -0.01, 100.01,                 # boundary: just outside the range
    "abc", "", None,               # invalid: not a number
    True,                          # invalid: a boolean is not a mark
    math.nan, math.inf,            # invalid: special float values
])
def test_invalid_marks_are_rejected(conn, lecturer, mark):
    with pytest.raises(ValueError):
        record_grade(conn, lecturer, "S001", "CS101", mark)
    assert conn.execute("SELECT COUNT(*) FROM grades").fetchone()[0] == 0


@pytest.mark.parametrize("mark, result", [
    (40, "Pass"), (39.99, "Fail"),   # boundary: pass mark is 40
    (100, "Pass"), (0, "Fail"),
])
def test_pass_mark_boundary(mark, result):
    assert get_result(mark) == result


# --- Module codes: FR03, FR05 ------------------------------------------------
@pytest.mark.parametrize("typed, stored", [
    ("CS101", "CS101"), (" cs101 ", "CS101"), ("MATH2001", "MATH2001")])
def test_module_code_is_normalised(conn, lecturer, typed, stored):
    record_grade(conn, lecturer, "S001", typed, 50)
    assert conn.execute("SELECT module FROM grades").fetchone()[0] == stored


@pytest.mark.parametrize("bad", ["", "   ", "CS/101", "../etc", "CS 101",
                                 "101", "C1"])
def test_bad_module_codes_are_rejected(conn, lecturer, bad):
    with pytest.raises(ValueError, match="Module code"):
        record_grade(conn, lecturer, "S001", bad, 50)


# --- Student profiles: FR02 --------------------------------------------------
@pytest.mark.parametrize("sid, email", [
    ("S010", "new@college.example"),          # normal
    ("S100000", "a@b.co"),                    # boundary: long ID, short email
])
def test_valid_profiles_are_added(conn, admin, sid, email):
    add_student(conn, admin, sid, "New Person", "BSc Computing", email)
    assert get_student(conn, sid)["email"] == email


@pytest.mark.parametrize("sid, name, email", [
    ("S01", "Ann", "a@college.example"),      # boundary: ID too short
    ("X010", "Ann", "a@college.example"),     # invalid: wrong prefix
    ("S010", "   ", "a@college.example"),     # invalid: blank name
    ("S010", "Ann", "not-an-email"),          # invalid: email
    ("S001", "Ann", "a@college.example"),     # invalid: duplicate ID
])
def test_invalid_profiles_are_rejected(conn, admin, sid, name, email):
    with pytest.raises(ValueError):
        add_student(conn, admin, sid, name, "BSc Computing", email)


def test_update_trims_spaces_like_add_does(conn, admin):
    update_student(conn, admin, "S003", course="  BSc AI  ")
    assert get_student(conn, "S003")["course"] == "BSc AI"
