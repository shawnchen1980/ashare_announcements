from __future__ import annotations

import argparse
import json
from typing import Any

from .service import get_announcements
from .util import to_iso_local


def _result_to_jsonable(result) -> dict[str, Any]:
    return {
        "code": result.code,
        "name": result.name,
        "kind": result.kind,
        "announcements": [
            {
                "title": a.title,
                "published_at": to_iso_local(a.published_at),
                "url": a.url,
            }
            for a in result.announcements
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ashare-announcements")
    parser.add_argument("code", help="股票或基金代码，如 600519 / 300762 / 000001")
    parser.add_argument("--kind", choices=["auto", "stock", "fund"], default="auto")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--limit", type=int, default=0, help="最多输出多少条(0 表示不限制)")

    args = parser.parse_args(argv)

    result = get_announcements(args.code, kind=args.kind)

    anns = result.announcements
    if args.limit and args.limit > 0:
        anns = anns[: args.limit]

    if args.json:
        payload = _result_to_jsonable(result)
        payload["announcements"] = payload["announcements"][: len(anns)]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"代码: {result.code}")
    print(f"名称: {result.name}")
    print(f"类型: {result.kind}")
    print(f"公告数(近一年): {len(anns)}")

    for a in anns:
        print(f"{to_iso_local(a.published_at)}\t{a.title}\t{a.url}")

    return 0
