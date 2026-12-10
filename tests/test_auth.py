import unittest

from sms.auth import login, require, AuthError, hash_password
from tests.helpers import fresh_db, STUDENT


class TestAuth(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        self.addCleanup(self.conn.close)

    def test_valid_login_returns_role(self):                        # FR01
        self.assertEqual(login(self.conn, "lecturer1", "Teach@123")["role"], "lecturer")

    def test_wrong_password_rejected(self):                         # FR01
        with self.assertRaises(AuthError):
            login(self.conn, "lecturer1", "wrong")

    def test_passwords_are_hashed_not_stored(self):                 # NFR01
        row = self.conn.execute("SELECT password_hash FROM users WHERE username='admin'").fetchone()
        self.assertNotIn("Admin@123", row["password_hash"])
        self.assertEqual(len(row["password_hash"]), 64)
        self.assertNotEqual(hash_password("x")[1], hash_password("x")[1])   # random salt

    def test_account_locks_after_three_failures(self):              # NFR01
        for _ in range(3):
            with self.assertRaises(AuthError):
                login(self.conn, "s001", "bad")
        with self.assertRaisesRegex(AuthError, "locked"):
            login(self.conn, "s001", "Study@123")                    # even the right password

    def test_role_permissions(self):                                # FR06
        with self.assertRaises(AuthError):
            require(STUDENT, "record_grade")
