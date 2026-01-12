from __future__ import annotations

from datetime import datetime

import akshare as ak
import pandas as pd

from ..models import Announcement
from ..util import now_utc, one_year_ago


def _parse_fund_date(s: str) -> datetime:
    return datetime.strptime(str(s).strip(), "%Y-%m-%d")


def _as_announcements(df: pd.DataFrame) -> tuple[str, list[Announcement]]:
    if df is None or df.empty:
        return "", []

    name = ""
    out: list[Announcement] = []

    cutoff = one_year_ago(now_utc()).replace(tzinfo=None)

    for _, row in df.iterrows():
        title = str(row.get("公告标题") or "").strip()
        fund_name = str(row.get("基金名称") or "").strip()
        date_s = str(row.get("公告日期") or "").strip()
        report_id = str(row.get("报告ID") or "").strip()

        if not name and fund_name:
            name = fund_name

        if not title or not date_s or not report_id:
            continue

        published_at = _parse_fund_date(date_s)
        if published_at < cutoff:
            continue

        url = f"http://np-info.eastmoney.com/wap/notice/?infocode={report_id}"
        out.append(Announcement(title=title, published_at=published_at, url=url))

    out.sort(key=lambda x: x.published_at, reverse=True)
    return name, out


def get_fund_announcements(fund_code: str, *, timeout: float = 30.0) -> tuple[str, list[Announcement]]:
    symbol = fund_code.strip()
    if not symbol.isdigit() or len(symbol) != 6:
        raise ValueError(f"基金代码格式不支持: {fund_code}")

    _ = timeout

    dfs: list[pd.DataFrame] = []
    dfs.append(ak.fund_announcement_dividend_em(symbol=symbol))
    dfs.append(ak.fund_announcement_report_em(symbol=symbol))
    dfs.append(ak.fund_announcement_personnel_em(symbol=symbol))

    merged = pd.concat([d for d in dfs if d is not None and not d.empty], ignore_index=True)
    return _as_announcements(merged)
