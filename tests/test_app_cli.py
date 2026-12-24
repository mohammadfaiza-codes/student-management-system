"""Tests for the command-line interface (app.py), using scripted input."""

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


def test_lecturer_records_grade_and_saves_report(
        monkeypatch, capsys, tmp_path):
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


def test_admin_adds_and_updates_student_from_menu(monkeypatch, capsys,
                                                  tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "Admin@123",
                        "2", "S020", "Mona Saleh", "BSc AI",
                        "mona@college.example",
                        "3", "S020", "Mona Al-Saleh", "",
                        "mona.s@college.example", "1", "0")
    assert "Student added." in out and "Student updated." in out
    assert "Mona Al-Saleh" in out and "mona.s@college.example" in out


def test_unlock_menu_when_nothing_is_locked(monkeypatch, capsys, tmp_path):
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "Admin@123",
                        "5", "0")
    assert "No accounts are locked." in out


def test_report_that_cannot_be_saved_shows_error(monkeypatch, capsys,
                                                 tmp_path):
    (tmp_path / "report_CS101.csv").mkdir()       # blocks the file name
    code, out = run_app(monkeypatch, capsys, tmp_path,
                        "lecturer1", "Teach@123", "2", "S001", "CS101", "60",
                        "3", "CS101", "0")
    assert "Error: could not save the file" in out and code == 0


def test_password_is_hidden_in_a_real_terminal(monkeypatch):
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("getpass.getpass", lambda prompt: " Secret1 ")
    assert app.ask("Password: ", secret=True) == "Secret1"


def test_typed_input_is_not_echoed_in_a_real_terminal(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: " admin ")
    assert app.ask("Username: ") == "admin"
    assert capsys.readouterr().out == ""


def test_student_sees_marks_recorded_by_lecturer(monkeypatch, capsys,
                                                 tmp_path):
    db = tmp_path / "test.db"
    run_app(monkeypatch, capsys, tmp_path, "lecturer1", "Teach@123",
            "2", "S001", "CS101", "38.5", "0", db=db)
    code, out = run_app(monkeypatch, capsys, tmp_path, "s001", "Study@123",
                        "1", "0", db=db)
    assert "CS101      38.5  Fail" in out


def test_end_to_end_as_a_real_program(tmp_path):
    """Run app.py as a separate process, exactly as a user would."""
    import subprocess
    import sys
    from pathlib import Path
    app_file = Path(__file__).resolve().parent.parent / "app.py"
    result = subprocess.run(
        [sys.executable, str(app_file), str(tmp_path / "e2e.db")],
        input="admin\nAdmin@123\n1\n0\n", capture_output=True, text=True,
        timeout=30, cwd=tmp_path)
    assert result.returncode == 0
    assert "Welcome, admin (admin)" in result.stdout
    assert result.stderr == ""                       # no traceback


def test_unlocking_an_account_that_is_not_locked(monkeypatch, capsys,
                                                 tmp_path):
    db = tmp_path / "test.db"
    for _ in range(3):
        run_app(monkeypatch, capsys, tmp_path, "s002", "bad", db=db)
    code, out = run_app(monkeypatch, capsys, tmp_path, "admin", "Admin@123",
                        "5", "s001", "0", db=db)       # typo: s001 not s002
    assert "Error: s001 is not locked" in out
    assert "unlocked." not in out
