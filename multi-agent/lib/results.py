"""results.py - every step saves its numbers in data/results, so the lab page can draw them."""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data" / "results"


def save(name: str, data) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def load(name: str):
    path = DIR / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
