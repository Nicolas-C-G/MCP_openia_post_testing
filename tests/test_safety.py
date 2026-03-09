import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from server import ensure_safe_sql

tests = [
    "SELECT * FROM users",
    "SELECT * FROM users;",
    "DELETE FROM users",
    "UPDATE users SET name='x'",
    "SELECT * FROM users LIMIT 10",
]

for sql in tests:
    try:
        result = ensure_safe_sql(sql)
        print(f"OK: {sql} -> {result}")
    except Exception as e:
        print(f"BLOCKED: {sql} -> {e}")