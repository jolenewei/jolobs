import hashlib
import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(__file__), "db", "seen_jobs.sqlite")


def _get_connection(db_path=DB_PATH):
    """Get a SQLite connection, creating the db directory and table if needed."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS seen_jobs (
            job_id      TEXT PRIMARY KEY,
            source      TEXT,
            company     TEXT,
            title       TEXT,
            url         TEXT,
            first_seen  TEXT
        )
        """
    )
    conn.commit()
    return conn


def make_job_id(company, title):
    """Generate a dedup ID by hashing normalized company + title."""
    raw = f"{company}:{title}".lower().strip()
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def filter_new(jobs_df, db_path=DB_PATH):
    """Filter a jobspy DataFrame to only jobs we haven't seen before.

    Returns a new DataFrame with duplicates removed.
    Also inserts the new jobs into the seen_jobs table.
    """
    conn = _get_connection(db_path)
    new_rows = []

    for idx, row in jobs_df.iterrows():
        company = str(row.get("company", ""))
        title = str(row.get("title", ""))
        job_id = make_job_id(company, title)

        cursor = conn.execute("SELECT 1 FROM seen_jobs WHERE job_id = ?", (job_id,))
        if cursor.fetchone() is None:
            # New job — insert and keep it
            conn.execute(
                "INSERT INTO seen_jobs (job_id, source, company, title, url, first_seen) VALUES (?, ?, ?, ?, ?, ?)",
                (job_id, "linkedin", company, title, str(row.get("job_url", "")), datetime.now().isoformat()),
            )
            new_rows.append(idx)

    conn.commit()
    conn.close()

    return jobs_df.loc[new_rows]


def prune_old(days=90, db_path=DB_PATH):
    """Delete seen_jobs entries older than `days` days."""
    conn = _get_connection(db_path)
    conn.execute(
        "DELETE FROM seen_jobs WHERE first_seen < datetime('now', ?)",
        (f"-{days} days",),
    )
    conn.commit()
    conn.close()
