"""Presentation layer: command-line interface for the Student Management System.

Run:  python app.py            (creates sms.db with demo users on first run)
"""

import getpass
import sys

from sms.auth import login, AuthError
from sms.database import get_connection, init_db
from sms.seed import seed_demo

MENUS = {          # options are added as each feature is built
    "admin": [("0", "Log out")],
    "lecturer": [("0", "Log out")],
    "student": [("0", "Log out")],
}


def ask(prompt, secret=False):
    if secret and sys.stdin.isatty():
        return getpass.getpass(prompt)
    value = input(prompt)
    if not sys.stdin.isatty():
        print("*" * len(value) if secret else value)   # echo piped input so transcripts read clearly
    return value.strip()


def handle(conn, user, choice):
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
