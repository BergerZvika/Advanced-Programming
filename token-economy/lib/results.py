"""results.py - every step saves its measured numbers here, so the lab page can draw them."""
import json
from pathlib import Path

import llm

DIR = Path(__file__).resolve().parent.parent / "data" / "results"


def save(name: str, data) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    path = DIR / f"{name}.json"
    if not llm.online() and path.exists() and json.loads(path.read_text(encoding="utf-8")).get("online"):
        return                       # never replace a real measurement with offline estimates
    payload = {"model": llm.MODEL, "online": llm.online(), "data": data}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
