import os
import psycopg2

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")

conn = psycopg2.connect(DATABASE_URL)

with conn.cursor() as cur:
    cur.execute("""
        SELECT  username created_at
        FROM users
        ORDER BY created_at DESC
    """)

    for user in cur.fetchall():
        print(user)

conn.close()