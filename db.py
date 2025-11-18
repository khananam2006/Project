import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

DB_CONFIG = {
    "NAME": os.getenv("PG_NAME", "kpa_db"),
    "USER": os.getenv("PG_USER", "postgres"),
    "PASSWORD": os.getenv("PG_PASSWORD", "Admin"),
    "HOST": os.getenv("PG_HOST", "127.0.0.1"),
    "PORT": int(os.getenv("PG_PORT", "5432")),
}

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS emotion_records (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    mobile TEXT NOT NULL,
    father_name TEXT,
    address TEXT,
    bio TEXT,
    emotion TEXT,
    confidence DOUBLE PRECISION,
    captured_at TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()
);
"""

INSERT_SQL = """
INSERT INTO emotion_records (name, mobile, father_name, address, bio, emotion, confidence, captured_at)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
RETURNING id;
"""

RECENT_SQL = """
SELECT id, name, mobile, father_name, address, bio, emotion, confidence, captured_at
FROM emotion_records
ORDER BY captured_at DESC
LIMIT %s;
"""

def get_connection():
    conn = psycopg2.connect(
        dbname=DB_CONFIG["NAME"],
        user=DB_CONFIG["USER"],
        password=DB_CONFIG["PASSWORD"],
        host=DB_CONFIG["HOST"],
        port=DB_CONFIG["PORT"],
        cursor_factory=RealDictCursor,
    )
    return conn


def ensure_tables():
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(TABLE_SQL)
    finally:
        conn.close()


def insert_record(name: str, mobile: str, father_name: str, address: str, bio: str, emotion: str, confidence: float, captured_at: datetime | None = None) -> int:
    if captured_at is None:
        captured_at = datetime.utcnow()
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(INSERT_SQL, (name, mobile, father_name, address, bio, emotion, confidence, captured_at))
                row = cur.fetchone()
                return int(row["id"]) if row and "id" in row else -1
    finally:
        conn.close()


def fetch_recent(limit: int = 20):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(RECENT_SQL, (limit,))
                return cur.fetchall()
    finally:
        conn.close()


if __name__ == "__main__":
    ensure_tables()
    print("Table ensured.")
