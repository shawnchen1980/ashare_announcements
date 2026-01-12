from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Announcement:
    title: str
    published_at: datetime
    url: str


@dataclass(frozen=True)
class QueryResult:
    code: str
    name: str
    kind: str  # "stock" or "fund"
    announcements: list[Announcement]
