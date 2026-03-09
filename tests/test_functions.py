import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from server import ensure_safe_sql, list_tables, get_table_schema, query_readonly

print("Testing ensure_safe_sql...")
print(ensure_safe_sql("SELECT * FROM users"))

print("\nTesting list_tables...")
print(list_tables())

print("\nTesting get_table_schema...")
print(get_table_schema("test_users")) 

print("\nTesting query_readonly...")
print(query_readonly("SELECT * FROM test_users LIMIT 5"))