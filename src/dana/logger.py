import os
import json
import time
import psycopg

from pathlib import Path
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

load_dotenv()

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_FILE = LOG_DIR / "queries.jsonl"


def save_to_postgres(question, answer, sources):
    with psycopg.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        dbname=os.getenv("PG_DB"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD"),
        connect_timeout=3,
    ) as conn:
        conn.execute(
            "INSERT INTO queries (question, answer, sources) VALUES (%s, %s, %s)",
            (question, answer, Jsonb(sources)),
        )


def log_query(question, answer, sources):
    LOG_DIR.mkdir(exist_ok=True)
    record = {
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "question": question,
        "answer": answer,
        "sources": sources,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    try:
        save_to_postgres(question, answer, sources)
    except Exception as e:
        print("[logger] ذخیره در Postgres انجام نشد:", e)