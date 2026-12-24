"""LO4 authentication tests, converted to pytest (FR01, FR06, NFR01)."""

import pytest

from sms.auth import AuthError, create_user, hash_password, login, require


def test_valid_login_returns_role(conn):                         # FR01
    assert login(conn, "lecturer1", "Teach@123")["role"] == "lecturer"


def test_wrong_password_rejected(conn):                          # FR01
    with pytest.raises(AuthError):
        login(conn, "lecturer1", "wrong")


def test_passwords_are_hashed_not_stored(conn):                  # NFR01
    row = conn.execute("SELECT password_hash FROM users "
                       "WHERE username = 'admin'").fetchone()
    assert "Admin@123" not in row["password_hash"]
    assert len(row["password_hash"]) == 64          # SHA-256 in hex
    assert hash_password("x")[1] != hash_password("x")[1]   # random salt


def test_account_locks_after_three_failures(conn):               # NFR01
    for _ in range(3):
        with pytest.raises(AuthError):
            login(conn, "s001", "bad")
    with pytest.raises(AuthError, match="locked"):
        login(conn, "s001", "Study@123")            # even the right one


@pytest.mark.parametrize("role, action", [
    ("student", "record_grade"), ("student", "view_students"),
    ("lecturer", "manage_students"), ("lecturer", "unlock_accounts"),
])
def test_role_permissions(role, action):                         # FR06
    with pytest.raises(AuthError, match="Permission denied"):
        require({"username": "x", "role": role}, action)


def test_unknown_role_is_rejected(conn):
    with pytest.raises(ValueError, match="Unknown role"):
        create_user(conn, "guest", "pw", "visitor")
