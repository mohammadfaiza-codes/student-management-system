"""Presentation layer: command-line interface for the Student Management System.

Run:  python app.py            (creates sms.db with demo users on first run)
"""

import getpass
import sys

from sms.auth import login, AuthError
from sms.database import get_connection, init_db
from sms.grades import record_grade, view_own_results
from sms.reports import module_report, export_report
from sms.seed import seed_demo
from sms.students import add_student, update_student, list_students

MENUS = {
    "admin": [("1", "List students"), ("2", "Add student"), ("3", "Update student"),
              ("4", "Module report"), ("0", "Log out")],
    "lecturer": [("1", "List students"), ("2", "Record grade"), ("3", "Module report"), ("0", "Log out")],
    "student": [("1", "View my results"), ("0", "Log out")],
}


def ask(prompt, secret=False):
    if secret and sys.stdin.isatty():
        return getpass.getpass(prompt)
    value = input(prompt)
    if not sys.stdin.isatty():
        print("*" * len(value) if secret else value)   # echo piped input so transcripts read clearly
    return value.strip()


def show_students(conn, user):
    print(f"\n{'ID':<6}{'Name':<16}{'Course':<18}Email")
    for s in list_students(conn, user):
        print(f"{s['student_id']:<6}{s['name']:<16}{s['course']:<18}{s['email']}")


def show_report(conn, user):
    report = module_report(conn, user, ask("Module code: "))
    print(f"\nREPORT {report['module']}: {report['students']} students | average {report['average']} | "
          f"passed {report['passed']} ({report['pass_rate']}%)")
    print(f"Highest: {report['highest']['name']} ({report['highest']['mark']}) | "
          f"Lowest: {report['lowest']['name']} ({report['lowest']['mark']})")
    path = export_report(report, f"report_{report['module']}.csv")
    print(f"Saved {path}")


def handle(conn, user, choice):
    role = user["role"]
    if role == "admin" and choice == "1" or role == "lecturer" and choice == "1":
        show_students(conn, user)
    elif role == "admin" and choice == "2":
        add_student(conn, user, ask("Student ID: "), ask("Name: "), ask("Course: "), ask("Email: "))
        print("Student added.")
    elif role == "admin" and choice == "3":
        sid = ask("Student ID: ")
        update_student(conn, user, sid, course=ask("New course (blank = keep): "),
                       email=ask("New email (blank = keep): "))
        print("Student updated.")
    elif role == "lecturer" and choice == "2":
        record_grade(conn, user, ask("Student ID: "), ask("Module code: "), ask("Mark (0-100): "))
        print("Grade recorded.")
    elif choice == "4" and role == "admin" or choice == "3" and role == "lecturer":
        show_report(conn, user)
    elif role == "student" and choice == "1":
        sid, results = view_own_results(conn, user)
        print(f"\nResults for {sid}:")
        for r in results or [{"module": "-", "mark": "-", "result": "no grades yet"}]:
            print(f"  {r['module']:<8}{r['mark']:>6}  {r['result']}")
    else:
        print("Invalid option.")


def main(db_path="sms.db"):
    conn = get_connection(db_path)
    init_db(conn)
    if seed_demo(conn):
        print("Demo database created (see README for demo accounts).")
    print("=== Student Management System ===")
    try:
        user = login(conn, ask("Username: "), ask("Password: ", secret=True))
    except AuthError as err:
        print(f"Login failed: {err}")
        return 1
    print(f"Welcome, {user['username']} ({user['role']})")
    while True:
        print("\n" + " | ".join(f"{k}. {label}" for k, label in MENUS[user["role"]]))
        choice = ask("Choose: ")
        if choice == "0":
            print("Logged out.")
            return 0
        try:
            handle(conn, user, choice)
        except (ValueError, AuthError) as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    sys.exit(main())
