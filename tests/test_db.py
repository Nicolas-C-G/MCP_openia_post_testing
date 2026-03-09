import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

DB_DSN = os.environ["DB_DSN"]

with psycopg.connect(DB_DSN) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT version();")
        print(cur.fetchone())