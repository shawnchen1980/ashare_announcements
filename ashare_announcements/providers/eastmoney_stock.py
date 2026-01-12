from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import requests

from ..models import Announcement
from ..util import one_year_ago, now_utc, parse_eastmoney_dt


@dataclass(frozen=True)
class StockIdentity:
    code: str
    market_code: str  # "0" SZ, "1" SH


def _infer_stock_identity(user_code: str) -> StockIdentity:
    raw = user_code.strip().upper()
    if raw.startswith("SZ"):
        return StockIdentity(code=raw[2:], market_code="0")
    if raw.startswith("SH"):
        return StockIdentity(code=raw[2:], market_code="1")

    if not raw.isdigit() or len(raw) != 6:
        raise ValueError(f"股票代码格式不支持: {user_code}")

    if raw.startswith("6"):
        return StockIdentity(code=raw, market_code="1")
    return StockIdentity(code=raw, market_code="0")


def _request_ann_page(*, stock: StockIdentity, page_index: int, page_size: int, timeout: float) -> dict[str, Any]:
    url = "https://np-anotice-stock.eastmoney.com/api/security/ann"
    params = {
        "page_size": str(page_size),
        "page_index": str(page_index),
        "market_code": stock.market_code,
        "stock_list": stock.code,
        "client_source": "web",
    }
    resp = requests.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    if not isinstance(data, dict):
        raise RuntimeError("公告接口返回非 JSON 对象")
    return data


def get_stock_announcements(user_code: str, *, timeout: float = 10.0) -> tuple[str, list[Announcement]]:
    stock = _infer_stock_identity(user_code)

    cutoff = one_year_ago(now_utc()).replace(tzinfo=None)

    name: str | None = None
    out: list[Announcement] = []

    page_index = 1
    page_size = 100

    while True:
        payload = _request_ann_page(stock=stock, page_index=page_index, page_size=page_size, timeout=timeout)
        if payload.get("success") != 1:
            raise RuntimeError(f"公告接口调用失败: {payload.get('error')}")

        data = payload.get("data") or {}
        items = data.get("list") or []
        if not items:
            break

        for item in items:
            codes = item.get("codes") or []
            if name is None and codes and isinstance(codes[0], dict):
                name = str(codes[0].get("short_name") or "")

            title = str(item.get("title") or item.get("title_ch") or "")
            display_time = str(item.get("display_time") or "")
            art_code = str(item.get("art_code") or "")

            if not title or not display_time or not art_code:
                continue

            published_at = parse_eastmoney_dt(display_time)
            if published_at < cutoff:
                continue

            url = f"http://np-info.eastmoney.com/wap/notice/?infocode={art_code}"
            out.append(Announcement(title=title, published_at=published_at, url=url))

        last_item = items[-1]
        last_dt_raw = str(last_item.get("display_time") or "")
        try:
            last_dt = parse_eastmoney_dt(last_dt_raw)
        except Exception:
            last_dt = datetime.max

        if last_dt < cutoff:
            break

        page_index += 1

    out.sort(key=lambda x: x.published_at, reverse=True)
    return (name or ""), out
