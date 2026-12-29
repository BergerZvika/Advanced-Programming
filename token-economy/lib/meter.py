"""
meter.py - turn token counts into money (cloud) and seconds (local), and keep a running bill.

Prices: Claude API list prices in USD per MILLION tokens, December 2026, from
https://platform.claude.com/docs/en/about-claude/pricing  (check that page: prices change).
Our local model has its own tokenizer, so a Claude bill computed from llama's token counts is an
ESTIMATE of the order of magnitude, not an invoice. The ratios between techniques are what matter.

  input        a token you send (system prompt, tools, history, documents, the question)
  output       a token the model writes: 5x the price of input on every model below
  cache_write  sending a prefix that is stored in the prompt cache (1.25x input, 5-minute cache)
  cache_read   a prefix read back from the cache (0.05x input on these models: 20x cheaper)
  batch        the Message Batches API: half price for jobs that may wait up to 24 hours
  CACHE_MIN    a prompt shorter than this is never cached (512 tokens on the models below)
"""
from __future__ import annotations

from dataclasses import dataclass, field

from llm import Usage

PRICES = {   # USD per 1,000,000 tokens
    "claude-haiku-5-5":  {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
    "claude-sonnet-5-6": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
    "claude-opus-5-6":   {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
}
DEFAULT = "claude-sonnet-5-6"
BATCH_DISCOUNT = 0.5
CACHE_MIN = 512


def cache_split(input_tokens: int, reusable: int) -> tuple[int, int]:
    """(cached, written) for a request whose first 'reusable' tokens equal the previous request.
    Too short to cache: nothing is cached or written. Otherwise the new part is written for next time."""
    if input_tokens < CACHE_MIN:
        return 0, 0
    cached = reusable if reusable >= CACHE_MIN else 0
    return cached, input_tokens - cached


def cached_dollars(u: Usage, reusable: int, model: str = DEFAULT) -> float:
    """The bill when the first 'reusable' input tokens are the same as in the previous request."""
    cached, written = cache_split(u.input, reusable)
    return dollars(u, model, cached, written)


def dollars(u: Usage, model: str = DEFAULT, cached: int = 0, written: int = 0, batch: bool = False) -> float:
    """The bill for one request. cached = input tokens read from the prompt cache,
    written = input tokens stored in the cache by this request (both are part of u.input)."""
    p = PRICES[model]
    fresh = u.input - cached - written
    cost = (fresh * p["input"] + cached * p["cache_read"] + written * p["cache_write"]
            + u.output * p["output"]) / 1e6
    return cost * (BATCH_DISCOUNT if batch else 1)


def money(x: float) -> str:
    """$0.000123 -> '$0.000123', $12.3 -> '$12.30': enough digits to see small differences."""
    return f"${x:,.2f}" if x >= 1 else f"${x:.6f}".rstrip("0") if x > 0 else "$0"


def per_million(x: float, calls: int = 1) -> str:
    """What a million such requests would cost: the number a product manager cares about."""
    return money(x / calls * 1e6)


@dataclass
class Line:
    label: str
    usage: Usage
    cached: int = 0
    written: int = 0


@dataclass
class Meter:
    """A running bill: record every request, print one table at the end."""
    lines: list[Line] = field(default_factory=list)

    def add(self, label: str, usage: Usage, cached: int = 0, written: int = 0) -> Usage:
        self.lines.append(Line(label, usage, cached, written))
        return usage

    @property
    def total(self) -> Usage:
        t = Usage()
        for line in self.lines:
            t = t + line.usage
        return t

    def cost(self, model: str = DEFAULT) -> float:
        return sum(dollars(line.usage, model, line.cached, line.written) for line in self.lines)

    def table(self, model: str = DEFAULT, title: str = "") -> str:
        rows = [title] if title else []
        rows.append(f"   {'request':34} {'input':>7} {'output':>7} {'local s':>8} {model:>18}")
        for line in self.lines:
            u = line.usage
            rows.append(f"   {line.label[:34]:34} {u.input:>7} {u.output:>7} {u.seconds:>8.1f} "
                        f"{money(dollars(u, model, line.cached, line.written)):>18}")
        t = self.total
        rows.append(f"   {'TOTAL':34} {t.input:>7} {t.output:>7} {t.seconds:>8.1f} {money(self.cost(model)):>18}")
        if t.estimated:
            rows.append("   (offline: token counts are estimates, seconds are 0)")
        return "\n".join(rows)
