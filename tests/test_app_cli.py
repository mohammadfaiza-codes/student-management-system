"""Tests for the command-line interface (app.py), using scripted input."""

import sqlite3

import pytest

import app


def run_app(monkeypatch, capsys, tmp_path, *typed, db=None):
    """Run app.main() with the given lines typed in; return (exit, output)."""
    answers = iter(typed)

    def fake_input(prompt=""):
        print(prompt, end="")
        try:
            return next(answers)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.chdir(tmp_path)
    code = app.main(str(db or tmp_path / "test.db"))
    return code, capsys.readouterr().out


def test_admin_lists_students(monkeypatch, capsys, tmp_path):     # normal
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "admin", "Admin@123", "1", "0")
    assert code == 0
    assert "Aisha Rahman" in out and "Logged out." in out


def test_lecturer_records_grade_and_saves_report(monkeypatch, capsys,
                                                  tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "lecturer1", "Teach@123", "2", "S001", "cs101", "72",
                        "3", "CS101", "0")
    assert "Grade recorded." in out
    assert "average 72.0" in out
    assert (tmp_path / "report_CS101.csv").exists()


def test_student_sees_results(monkeypatch, capsys, tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "s001", "Study@123", "1", "0")
    assert "Results for S001" in out and "no grades yet" in out


def test_wrong_password_fails_cleanly(monkeypatch, capsys, tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "nope")
    assert code == 1 and "Login failed" in out


def test_invalid_menu_option(monkeypatch, capsys, tmp_path):     # invalid
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "s001", "Study@123", "9", "0")
    assert "Invalid option." in out


def test_bad_input_shows_error_not_crash(monkeypatch, capsys, tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "lecturer1", "Teach@123", "2", "S001", "CS101",
                        "150", "0")
    assert "Error: Mark must be between 0 and 100" in out and code == 0


def test_module_code_with_slash_does_not_crash(monkeypatch, capsys,
                                               tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "lecturer1", "Teach@123", "3", "CS/101", "0")
    assert "Error: Module code" in out and code == 0


def test_end_of_input_exits_cleanly(monkeypatch, capsys, tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "Admin@123")
    assert code == 0 and "Goodbye" in out


def test_ctrl_c_exits_cleanly(monkeypatch, capsys, tmp_path):
    def interrupted(prompt=""):
        raise KeyboardInterrupt
    monkeypatch.setattr("builtins.input", interrupted)
    assert app.main(str(tmp_path / "t.db")) == 0
    assert "Goodbye" in capsys.readouterr().out


def test_database_that_cannot_open_gives_clear_error(capsys, tmp_path):
    folder = tmp_path / "sms.db"
    folder.mkdir()                       # a folder, not a database file
    assert app.main(str(folder)) == 1
    assert capsys.readouterr().out.startswith("Error: cannot open database")


def test_admin_unlocks_account_from_menu(monkeypatch, capsys, tmp_path):
    db = tmp_path / "test.db"
    for _ in range(3):
        run_app(monkeypatch, capsys, tmp_path, "s002", "bad", db=db)
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "Admin@123",
                        "5", "s002", "0", db=db)
    assert "Locked accounts: s002" in out and "s002 unlocked." in out
    code, out = run_app(monkeypatch, capsys, tmp_path, "s002", "Study@123",
                        "0", db=db)
    assert "Welcome, s002" in out


def test_sqlite_module_is_still_importable():
    assert sqlite3.sqlite_version
