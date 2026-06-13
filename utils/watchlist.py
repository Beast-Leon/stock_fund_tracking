"""本地自选列表(用于机会雷达扫描)的读写."""

import json
from pathlib import Path

WATCHLIST_FILE = Path(__file__).resolve().parent.parent / "data" / "watchlist.json"


def load_watchlist() -> list[dict]:
    if not WATCHLIST_FILE.exists():
        return []
    with open(WATCHLIST_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_watchlist(items: list[dict]) -> None:
    WATCHLIST_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(WATCHLIST_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def add_watchlist_item(item: dict) -> None:
    items = load_watchlist()
    if any(i["code"] == item["code"] and i["type"] == item["type"] for i in items):
        return
    items.append(item)
    save_watchlist(items)


def delete_watchlist_item(index: int) -> None:
    items = load_watchlist()
    if 0 <= index < len(items):
        items.pop(index)
        save_watchlist(items)
