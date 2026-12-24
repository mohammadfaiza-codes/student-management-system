"""Demo data so the prototype can be tried straight away.

All people, emails and passwords here are fictional test data.
"""

from sms.auth import create_user

DEMO_USERS = [
    ("admin", "Admin@123", "admin"),
    ("lecturer1", "Teach@123", "lecturer"),
    ("s001", "Study@123", "student"),
    ("s002", "Study@123", "student"),
]
DEMO_STUDENTS = [
    ("S001", "Aisha Rahman", "BSc Computing", "s001@college.example", "s001"),
    ("S002", "Omar Khalid", "BSc Computing", "s002@college.example", "s002"),
    ("S003", "Sara Ahmed", "BSc Data Science", "s003@college.example", None),
]


def seed_demo(conn):
    """Add the demo accounts and students to an empty database.

    Args:
        conn (sqlite3.Connection): Open database connection.

    Returns:
        bool: ``True`` if demo data was added, ``False`` if the database
        already had users (so real data is never overwritten).
    """
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        return False
    for username, password, role in DEMO_USERS:
        create_user(conn, username, password, role)
    conn.executemany("INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                     DEMO_STUDENTS)
    conn.commit()
    return True
