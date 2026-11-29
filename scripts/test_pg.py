import os

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

load_dotenv()

conn = psycopg.connect(
    host=os.getenv("PG_HOST"),
    port=os.getenv("PG_PORT"),
    dbname=os.getenv("PG_DB"),
    user=os.getenv("PG_USER"),
    password=os.getenv("PG_PASSWORD"),
)

with conn.cursor() as cur:
    cur.execute(
        "INSERT INTO queries (question, answer, sources) VALUES (%s, %s, %s) RETURNING id",
        ("سوال تست", "جواب تست", Jsonb([{"id": "chunk_1", "title": "تست"}])),
    )
    new_id = cur.fetchone()[0]
    print("ردیف ثبت شد، id =", new_id)

    cur.execute("SELECT question, answer, sources, created_at FROM queries WHERE id = %s", (new_id,))
    print(cur.fetchone())

    cur.execute("DELETE FROM queries WHERE id = %s", (new_id,))

conn.commit()
conn.close()
print("تست تمام شد (ردیف تست پاک شد)")