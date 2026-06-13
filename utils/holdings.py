"""本地持仓数据的读写."""

import json
from pathlib import Path

HOLDINGS_FILE = Path(__file__).resolve().parent.parent / "data" / "holdings.json"


def load_holdings() -> list[dict]:
    if not HOLDINGS_FILE.exists():
        return []
    with open(HOLDINGS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_holdings(holdings: list[dict]) -> None:
    HOLDINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HOLDINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(holdings, f, ensure_ascii=False, indent=2)


def add_holding(holding: dict) -> None:
    holdings = load_holdings()
    holdings.append(holding)
    save_holdings(holdings)


def delete_holding(index: int) -> None:
    holdings = load_holdings()
    if 0 <= index < len(holdings):
        holdings.pop(index)
        save_holdings(holdings)


def update_holding(index: int, holding: dict) -> None:
    holdings = load_holdings()
    if 0 <= index < len(holdings):
        holdings[index] = holding
        save_holdings(holdings)
