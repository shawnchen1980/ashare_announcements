from __future__ import annotations

from datetime import datetime, timedelta, timezone


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def one_year_ago(dt: datetime) -> datetime:
    return dt - timedelta(days=365)


def parse_eastmoney_dt(s: str) -> datetime:
    """Parse strings like '2026-01-09 18:12:10:567' or '2026-01-09 18:12:10'."""
    s = s.strip()
    if ":" in s:
        parts = s.split(":")
        if len(parts) >= 4:
            s = ":".join(parts[:3])
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def to_iso_local(dt: datetime) -> str:
    return dt.isoformat(sep=" ", timespec="seconds")
