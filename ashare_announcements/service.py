from __future__ import annotations

from .providers import get_fund_announcements, get_stock_announcements
from .models import QueryResult


def get_announcements(code: str, *, kind: str = "auto", timeout: float = 10.0) -> QueryResult:
    kind = kind.strip().lower()
    if kind not in {"auto", "stock", "fund"}:
        raise ValueError("kind 必须是 auto/stock/fund")

    if kind in {"stock", "auto"}:
        try:
            name, anns = get_stock_announcements(code, timeout=timeout)
            if anns:
                return QueryResult(code=code, name=name, kind="stock", announcements=anns)
            if kind == "stock":
                return QueryResult(code=code, name=name, kind="stock", announcements=[])
        except Exception:
            if kind == "stock":
                raise

    name, anns = get_fund_announcements(code)
    return QueryResult(code=code, name=name, kind="fund", announcements=anns)
