"""Data layer: SQLite connection, schema and demo data."""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    username        TEXT PRIMARY KEY,
    password_hash   TEXT NOT NULL,
    salt            TEXT NOT NULL,
    role            TEXT NOT NULL CHECK (role IN ('admin', 'lecturer', 'student')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked          INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    course     TEXT NOT NULL,
    email      TEXT NOT NULL,
    username   TEXT UNIQUE REFERENCES users(username)
);
CREATE TABLE IF NOT EXISTS grades (
    student_id  TEXT NOT NULL REFERENCES students(student_id),
    module      TEXT NOT NULL,
    mark        REAL NOT NULL CHECK (mark BETWEEN 0 AND 100),
    recorded_by TEXT NOT NULL REFERENCES users(username),
    PRIMARY KEY (student_id, module)
);
"""


def get_connection(path="sms.db"):
    """Open the database (':memory:' is used by the tests)."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    """Create the tables if they do not exist yet."""
    conn.executescript(SCHEMA)
    conn.commit()
