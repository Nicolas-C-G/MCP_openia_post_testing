import os
import re
import psycopg
from typing import Any
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("postgres-mcp")

# DB_DSN = postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE
DB_DSN = os.environ["DB_DSN"]
ALLOWED_SCHEMAS = {"public"}
DEFAULT_LIMIT = 100
MAX_LIMIT = 500

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|truncate|copy|grant|revoke|create)\b",
    re.IGNORECASE,
)

def get_conn():
    return psycopg.connect(DB_DSN)

def ensure_safe_sql(sql: str) -> str:
    sql_clean = sql.strip()

    if ";" in sql_clean:
        raise ValueError("Multiple statements are not allowed.")

    if not sql_clean.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    if FORBIDDEN.search(sql_clean):
        raise ValueError("Forbidden SQL keyword detected.")

    if "limit" not in sql_clean.lower():
        sql_clean += f" LIMIT {DEFAULT_LIMIT}"

    return sql_clean

@mcp.tool()
def list_tables() -> list[dict[str, Any]]:
    query = """
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_schema = ANY(%s)
    ORDER BY table_schema, table_name
    """
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(query, (list(ALLOWED_SCHEMAS),))
        rows = cur.fetchall()
    return [{"schema": r[0], "table": r[1]} for r in rows]

@mcp.tool()
def get_table_schema(table_name: str) -> list[dict[str, Any]]:
    query = """
    SELECT table_schema, table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = ANY(%s)
      AND table_name = %s
    ORDER BY ordinal_position
    """
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(query, (list(ALLOWED_SCHEMAS), table_name))
        rows = cur.fetchall()
    return [
        {"schema": r[0], "table": r[1], "column": r[2], "type": r[3]}
        for r in rows
    ]

@mcp.tool()
def query_readonly(sql: str) -> list[dict[str, Any]]:
    safe_sql = ensure_safe_sql(sql)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SET statement_timeout = 5000")
        cur.execute(safe_sql)
        cols = [d.name for d in cur.description]
        rows = cur.fetchall()
    return [dict(zip(cols, row)) for row in rows]

if __name__ == "__main__":
    mcp.run()