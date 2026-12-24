"""Presentation layer: command-line interface for the Student Management
System.

Run:  python app.py [database file]      (default: sms.db)

The first run creates the database with the demo accounts listed in the
README. Each role sees only its own numbered menu (FR06), and every error
is shown as a one-line message instead of a crash (NFR03).
"""

import getpass
import sqlite3
import sys

from sms.auth import (AuthError, list_locked_accounts, login,
                      unlock_account)
from sms.database import get_connection, init_db
from sms.grades import record_grade, view_own_results
from sms.reports import export_report, module_report, report_filename
from sms.seed import seed_demo
from sms.students import add_student, list_students, update_student

DEFAULT_DB = "sms.db"


def ask(prompt, secret=False):
    """Read one line from the user, stripped of spaces.

    Args:
        prompt (str): Text shown before the cursor.
        secret (bool): Hide what is typed (for passwords) when running in
            a real terminal.

    Returns:
        str: What the user typed.
    """
    if secret and sys.stdin.isatty():
        return getpass.getpass(prompt).strip()
    value = input(prompt)
    if not sys.stdin.isatty():
        # echo piped input so recorded transcripts read clearly
        print("*" * len(value) if secret else value)
    return value.strip()


# --- One function per menu action ------------------------------------------
def show_students(conn, user):
    """Print every student profile as a table (FR02)."""
    print(f"\n{'ID':<6}{'Name':<16}{'Course':<18}Email")
    for s in list_students(conn, user):
        print(f"{s['student_id']:<6}{s['name']:<16}{s['course']:<18}"
              f"{s['email']}")


def add_student_action(conn, user):
    """Ask for a new student's details and save them (FR02)."""
    add_student(conn, user, ask("Student ID: "), ask("Name: "),
                ask("Course: "), ask("Email: "))
    print("Student added.")


def update_student_action(conn, user):
    """Ask which student to change and save the new details (FR02)."""
    student_id = ask("Student ID: ")
    update_student(conn, user, student_id,
                   name=ask("New name (blank = keep): "),
                   course=ask("New course (blank = keep): "),
                   email=ask("New email (blank = keep): "))
    print("Student updated.")


def record_grade_action(conn, user):
    """Ask for a student, module and mark and save the grade (FR03)."""
    record_grade(conn, user, ask("Student ID: "), ask("Module code: "),
                 ask("Mark (0-100): "))
    print("Grade recorded.")


def show_report(conn, user):
    """Print a module report and save it as a CSV file (FR05)."""
    report = module_report(conn, user, ask("Module code: "))
    print(f"\nREPORT {report['module']}: {report['students']} students | "
          f"average {report['average']} | passed {report['passed']} "
          f"({report['pass_rate']}%)")
    print(f"Highest: {report['highest']['name']} "
          f"({report['highest']['mark']}) | "
          f"Lowest: {report['lowest']['name']} ({report['lowest']['mark']})")
    path = export_report(report, report_filename(report))
    print(f"Saved {path}")


def show_own_results(conn, user):
    """Print the logged-in student's marks with Pass/Fail (FR04)."""
    student_id, results = view_own_results(conn, user)
    print(f"\nResults for {student_id}:")
    if not results:
        print("  no grades yet")
    for row in results:
        print(f"  {row['module']:<9}{row['mark']:>6.1f}  {row['result']}")


def unlock_action(conn, user):
    """Show locked accounts and unlock the one chosen (NFR01)."""
    locked = list_locked_accounts(conn, user)
    if not locked:
        print("No accounts are locked.")
        return
    print("Locked accounts: " + ", ".join(locked))
    username = ask("Username to unlock: ")
    if username not in locked:
        raise ValueError(f"{username} is not locked")
    unlock_account(conn, user, username)
    print(f"{username} unlocked.")


# Each role's menu: option -> (label, action). This single table drives
# both what is printed and what runs, so they can never disagree.
MENUS = {
    "admin": {"1": ("List students", show_students),
              "2": ("Add student", add_student_action),
              "3": ("Update student", update_student_action),
              "4": ("Module report", show_report),
              "5": ("Unlock account", unlock_action)},
    "lecturer": {"1": ("List students", show_students),
                 "2": ("Record grade", record_grade_action),
                 "3": ("Module report", show_report)},
    "student": {"1": ("View my results", show_own_results)},
}


def handle(conn, user, choice):
    """Run the menu option the user chose, or say it is not valid."""
    option = MENUS[user["role"]].get(choice)
    if option is None:
        print("Invalid option.")
        return
    _label, action = option
    action(conn, user)


def run_menu(conn, user):
    """Show the role's menu until the user logs out."""
    menu = MENUS[user["role"]]
    while True:
        print("\n" + " | ".join(f"{key}. {label}"
                                for key, (label, _) in menu.items())
              + " | 0. Log out")
        choice = ask("Choose: ")
        if choice == "0":
            print("Logged out.")
            return
        try:
            handle(conn, user, choice)
        except (ValueError, AuthError) as err:
            print(f"Error: {err}")
        except OSError as err:
            print(f"Error: could not save the file ({err.strerror})")


def main(db_path=DEFAULT_DB):
    """Start the application.

    Args:
        db_path (str): SQLite database file to use.

    Returns:
        int: 0 on a normal exit, 1 if login fails or the database cannot
        be opened.
    """
    try:
        conn = get_connection(db_path)
        init_db(conn)
        if seed_demo(conn):
            print("Demo database created (see README for demo accounts).")
    except sqlite3.Error as err:
        print(f"Error: cannot open database '{db_path}' ({err})")
        return 1
    try:
        print("=== Student Management System ===")
        try:
            user = login(conn, ask("Username: "),
                         ask("Password: ", secret=True))
        except AuthError as err:
            print(f"Login failed: {err}")
            return 1
        print(f"Welcome, {user['username']} ({user['role']})")
        run_menu(conn, user)
        return 0
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye.")                # Ctrl+D / Ctrl+C: leave tidily
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DB))
