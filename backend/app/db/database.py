"""SQLite database layer for anonymous aggregate stats and opt-in redacted feedback.

Raw user messages, full URLs, and phone numbers are NEVER stored.
"""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import aiosqlite

from app.config import get_settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS aggregate_stats (
    key TEXT PRIMARY KEY,
    count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS opt_in_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    verdict_was_correct INTEGER NOT NULL,
    user_label TEXT NOT NULL CHECK (user_label IN ('scam', 'legit', 'unsure')),
    predicted_verdict TEXT NOT NULL,
    redacted_text TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS phishing_feed_cache (
    url_hash TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    source TEXT NOT NULL,
    cached_at TEXT NOT NULL
);
"""


def _extract_sqlite_path(database_url: str) -> str:
    prefix = "sqlite+aiosqlite:///"
    if database_url.startswith(prefix):
        return database_url[len(prefix) :]
    if database_url == ":memory:":
        return ":memory:"
    return database_url


async def get_connection(db_path: str | None = None) -> aiosqlite.Connection:
    """Open an aiosqlite connection and ensure directory exists."""
    settings = get_settings()
    resolved = db_path or _extract_sqlite_path(settings.database_url)
    if resolved != ":memory:":
        Path(resolved).parent.mkdir(parents=True, exist_ok=True)
    conn = await aiosqlite.connect(resolved)
    conn.row_factory = aiosqlite.Row
    return conn


async def init_db(db_path: str | None = None) -> None:
    """Initialize SQLite tables and default aggregate keys."""
    conn = await get_connection(db_path)
    try:
        await conn.executescript(SCHEMA_SQL)
        for key in (
            "total_checks",
            "verdict_safe",
            "verdict_suspicious",
            "verdict_likely_scam",
        ):
            await conn.execute(
                "INSERT OR IGNORE INTO aggregate_stats (key, count) VALUES (?, 0)",
                (key,),
            )
        await conn.commit()
    finally:
        await conn.close()


async def increment_check_stats(
    verdict_key: str,
    categories: list[str],
    db_path: str | None = None,
) -> None:
    """Increment anonymous aggregate counters without storing message content."""
    stat_map = {
        "safe": "verdict_safe",
        "suspicious": "verdict_suspicious",
        "likely_scam": "verdict_likely_scam",
    }
    verdict_stat = stat_map.get(verdict_key)

    conn = await get_connection(db_path)
    try:
        await conn.execute(
            "INSERT INTO aggregate_stats (key, count) VALUES ('total_checks', 1) "
            "ON CONFLICT(key) DO UPDATE SET count = count + 1"
        )
        if verdict_stat:
            await conn.execute(
                "INSERT INTO aggregate_stats (key, count) VALUES (?, 1) "
                "ON CONFLICT(key) DO UPDATE SET count = count + 1",
                (verdict_stat,),
            )
        for category in set(categories):
            safe_cat = f"cat_{category}"
            await conn.execute(
                "INSERT INTO aggregate_stats (key, count) VALUES (?, 1) "
                "ON CONFLICT(key) DO UPDATE SET count = count + 1",
                (safe_cat,),
            )
        await conn.commit()
    finally:
        await conn.close()


async def get_stats_summary(db_path: str | None = None) -> dict[str, Any]:
    """Read anonymous aggregate stats."""
    conn = await get_connection(db_path)
    try:
        cursor = await conn.execute("SELECT key, count FROM aggregate_stats")
        rows = await cursor.fetchall()
        raw = {row["key"]: int(row["count"]) for row in rows}
    finally:
        await conn.close()

    top_categories = {
        k[4:]: v
        for k, v in sorted(raw.items(), key=lambda item: item[1], reverse=True)
        if k.startswith("cat_") and v > 0
    }
    return {
        "total_checks": raw.get("total_checks", 0),
        "verdict_distribution": {
            "safe": raw.get("verdict_safe", 0),
            "suspicious": raw.get("verdict_suspicious", 0),
            "likely_scam": raw.get("verdict_likely_scam", 0),
        },
        "top_categories": top_categories,
    }


async def save_opt_in_feedback(
    verdict_was_correct: bool,
    user_label: str,
    predicted_verdict: str,
    redacted_text: str | None,
    db_path: str | None = None,
) -> int:
    """Persist explicit opt-in feedback after redaction."""
    conn = await get_connection(db_path)
    try:
        cursor = await conn.execute(
            """
            INSERT INTO opt_in_feedback
                (verdict_was_correct, user_label, predicted_verdict, redacted_text, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1 if verdict_was_correct else 0,
                user_label,
                predicted_verdict,
                redacted_text,
                datetime.now(UTC).isoformat(),
            ),
        )
        await conn.commit()
        return int(cursor.lastrowid or 0)
    finally:
        await conn.close()
