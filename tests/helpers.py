from sms.database import get_connection, init_db
from sms.seed import seed_demo

ADMIN = {"username": "admin", "role": "admin"}
LECTURER = {"username": "lecturer1", "role": "lecturer"}
STUDENT = {"username": "s001", "role": "student"}


def fresh_db():
    conn = get_connection(":memory:")
    init_db(conn)
    seed_demo(conn)
    return conn
