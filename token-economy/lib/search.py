"""
search.py - a small keyword search over the course handbook (TF-IDF + cosine), standard library only.

The same idea as the RAG lab (mcp-rag/lib/rag_core.py), without numpy: this lab is about what the
search results COST when we paste them into a prompt, not about the search itself.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HANDBOOK = ROOT / "data" / "handbook"
STOP = set("a an the and or of to in on at by for with from as is are was were be it its this that i you we "
           "my your do does did can may will not no what which who when where why how all any each".split())


def words(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP:
            continue
        out.append(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w)
    return out


def load_documents(folder: Path = HANDBOOK) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.md"))}


@dataclass
class Chunk:
    id: str
    heading: str
    text: str


def chunks_of(docs: dict[str, str], max_words: int = 80) -> list[Chunk]:
    """One chunk per '## ' section; a long section is cut into pieces of max_words words."""
    out: list[Chunk] = []
    for name, text in docs.items():
        title, heading, buf, n = name, name, [], 0
        sections = []
        for line in text.splitlines():
            if line.startswith("## "):
                if "".join(buf).strip():
                    sections.append((heading, " ".join(buf).split()))
                heading, buf = f"{title} > {line[3:].strip()}", []
            elif line.startswith("# "):
                title = heading = line[2:].strip()
            else:
                buf.append(line)
        if "".join(buf).strip():
            sections.append((heading, " ".join(buf).split()))
        for heading, ws in sections:
            for start in range(0, len(ws), max_words):
                out.append(Chunk(f"{name}#{n}", heading, " ".join(ws[start:start + max_words])))
                n += 1
    return out


class Index:
    def __init__(self, docs: dict[str, str] | None = None, max_words: int = 80):
        self.chunks = chunks_of(docs or load_documents(), max_words)
        bags = [Counter(words(f"{c.heading} {c.text}")) for c in self.chunks]
        df = Counter(w for b in bags for w in b)
        n = len(bags)
        self.idf = {w: math.log((1 + n) / (1 + d)) + 1 for w, d in df.items()}
        self.vecs = [self._vec(b) for b in bags]

    def _vec(self, bag: Counter) -> dict[str, float]:
        v = {w: c * self.idf.get(w, 0) for w, c in bag.items() if w in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}

    def search(self, query: str, k: int = 3) -> list[tuple[float, Chunk]]:
        q = self._vec(Counter(words(query)))
        scored = [(sum(q.get(w, 0) * x for w, x in v.items()), c) for v, c in zip(self.vecs, self.chunks)]
        return [s for s in sorted(scored, key=lambda s: -s[0])[:k] if s[0] > 0]


def rag_prompt(question: str, hits: list[tuple[float, Chunk]]) -> str:
    sources = "\n".join(f"[{c.id}] {c.text}" for _, c in hits)
    return (f"Answer from these sources only, in one sentence. If they do not contain the answer, "
            f"say \"I don't know\".\n{sources}\nQuestion: {question}")


# question, facts a correct answer must contain (lower case), the document it is in (None = not in the handbook)
CASES = [
    ("How many points do I lose per late day?", ["5"], "deadlines.md"),
    ("What is the minimum exam grade to pass?", ["55"], "grading.md"),
    ("Where is the Moed A exam?", ["kaplan"], "exams.md"),
    ("When is Moed B?", ["april", "7"], "exams.md"),
    ("Can I bring a calculator to the exam?", ["not"], "exams.md"),
    ("How many students are in a final project team?", ["2", "3"], "projects.md"),
    ("What is on the cafeteria menu?", [], None),
]


ABSTAIN = ("don't know", "do not know", "don't have", "do not have", "not mention", "no information",
           "does not contain", "doesn't contain", "not in the", "does not say", "doesn't say")


def correct(answer: str, must: list[str]) -> bool:
    """Plain-code grading: every required fact appears; for a question the handbook cannot answer,
    the answer must say so (in any of the usual ways)."""
    low = answer.lower().replace("’", "'")
    if not must:
        return any(a in low for a in ABSTAIN)
    return all(f in low for f in must)
