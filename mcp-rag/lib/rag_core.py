"""
rag_core.py - the whole "R" of RAG in one small file (no external services).

Steps 2-4 of the lecture build each piece from scratch (chunk, embed, store); this module collects
the finished versions so steps 5-10 can import them:

    load_documents()  ->  chunk_document()  ->  TfidfEmbedder  ->  VectorIndex.search()

Only numpy is needed. The embedder is TF-IDF (keyword based), which is good
enough to learn the ideas. A real system swaps in a neural embedding model;
the rest of the pipeline stays exactly the same.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, asdict, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
HANDBOOK_DIR = ROOT / "data" / "handbook"

# ---------------------------------------------------------------- tokenizing
STOPWORDS = set("""
a an the and or but if of to in on at by for with from as is are was were be been
it its this that these those i you he she we they my your our their me him her us them
do does did can could may might will would should must not no so than then there here
what which who whom when where why how all any each every some such only own same very
up down out over under again about into through during before after above below
has have had having also just one two per
""".split())


def tokenize(text: str) -> list[str]:
    """Lower-case words, drop stopwords, strip a plural 's' ('grades' -> 'grade')."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for w in words:
        if w in STOPWORDS:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


# ------------------------------------------------------------------ documents
@dataclass
class Chunk:
    id: str            # "grading.md#2"
    doc: str           # "grading.md"
    heading: str       # "Grading Policy > Passing requirements"
    text: str


def load_documents(folder: Path = HANDBOOK_DIR) -> dict[str, str]:
    """Return {file name: full text} for every .md file in the folder."""
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.md"))}


def chunk_document(name: str, text: str, max_words: int = 80, overlap: int = 20) -> list[Chunk]:
    """
    Split one markdown document into chunks.

    1. First split by '## ' headings, so a chunk never mixes two topics.
       The heading keeps the document title: "Final Exam > Dates and rooms".
    2. A section longer than max_words is cut into windows of max_words,
       each window starting (max_words - overlap) words after the previous one.
    Every chunk keeps its heading, so the LLM (and the student) knows where it came from.
    """
    sections: list[tuple[str, str]] = []
    title = heading = name
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if "".join(buf).strip():
                sections.append((heading, "\n".join(buf).strip()))
            # "Final Exam > Dates and rooms": the document title stays in every heading
            heading, buf = f"{title} > {line[3:].strip()}", []
        elif line.startswith("# "):
            title = heading = line[2:].strip()
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((heading, "\n".join(buf).strip()))

    chunks: list[Chunk] = []
    for heading, body in sections:
        words = body.split()
        step = max(1, max_words - overlap)
        start = 0
        while True:
            piece = " ".join(words[start:start + max_words])
            chunks.append(Chunk(f"{name}#{len(chunks)}", name, heading, piece))
            if start + max_words >= len(words):
                break
            start += step
    return chunks


# ----------------------------------------------------------------- embedding
class TfidfEmbedder:
    """
    Turns text into a vector of numbers.

    vocabulary : every distinct word seen in the corpus -> one dimension
    tf         : how often the word appears in THIS text
    idf        : log((1 + N) / (1 + df)) + 1  -- rare words weigh more
    The vector is L2-normalised, so cosine similarity = dot product.
    """

    def __init__(self) -> None:
        self.vocab: dict[str, int] = {}
        self.idf: np.ndarray = np.zeros(0)

    def fit(self, texts: list[str]) -> "TfidfEmbedder":
        df: Counter[str] = Counter()
        for t in texts:
            df.update(set(tokenize(t)))
        self.vocab = {w: i for i, w in enumerate(sorted(df))}
        n = len(texts)
        self.idf = np.array([math.log((1 + n) / (1 + df[w])) + 1 for w in sorted(df)])
        return self

    def embed(self, text: str) -> np.ndarray:
        vec = np.zeros(len(self.vocab))
        for word, count in Counter(tokenize(text)).items():
            if word in self.vocab:                       # unknown words are ignored
                vec[self.vocab[word]] = count * self.idf[self.vocab[word]]
        norm = np.linalg.norm(vec)
        return vec / norm if norm else vec


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(a @ b / (na * nb)) if na and nb else 0.0


# -------------------------------------------------------------- vector index
@dataclass
class Hit:
    score: float
    chunk: Chunk


@dataclass
class VectorIndex:
    """An in-memory 'vector database': a matrix of chunk vectors + the chunks."""
    embedder: TfidfEmbedder = field(default_factory=TfidfEmbedder)
    chunks: list[Chunk] = field(default_factory=list)
    matrix: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))

    @classmethod
    def build(cls, docs: dict[str, str], max_words: int = 80, overlap: int = 20) -> "VectorIndex":
        chunks = [c for name, text in docs.items() for c in chunk_document(name, text, max_words, overlap)]
        # The heading is part of what we embed: it is a strong hint about the topic.
        texts = [f"{c.heading}. {c.text}" for c in chunks]
        embedder = TfidfEmbedder().fit(texts)
        matrix = np.vstack([embedder.embed(t) for t in texts])
        return cls(embedder, chunks, matrix)

    def search(self, query: str, k: int = 3) -> list[Hit]:
        q = self.embedder.embed(query)
        scores = self.matrix @ q                       # one dot product per chunk
        best = np.argsort(-scores)[:k]
        return [Hit(float(scores[i]), self.chunks[i]) for i in best if scores[i] > 0]

    # Persistence: a real vector DB stores this on disk; we use JSON.
    def save(self, path: Path) -> None:
        path.write_text(json.dumps({
            "vocab": self.embedder.vocab,
            "idf": self.embedder.idf.tolist(),
            "chunks": [asdict(c) for c in self.chunks],
            "matrix": self.matrix.round(6).tolist(),
        }), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "VectorIndex":
        data = json.loads(path.read_text(encoding="utf-8"))
        emb = TfidfEmbedder()
        emb.vocab, emb.idf = data["vocab"], np.array(data["idf"])
        return cls(emb, [Chunk(**c) for c in data["chunks"]], np.array(data["matrix"]))


# ------------------------------------------------------------ prompt building
def build_rag_prompt(question: str, hits: list[Hit]) -> str:
    """The 'A' of RAG: Augment the question with the retrieved context."""
    context = "\n\n".join(
        f'<source id="{h.chunk.id}" heading="{h.chunk.heading}">\n{h.chunk.text}\n</source>'
        for h in hits
    )
    return (
        "Answer the question using ONLY the sources below.\n"
        "Cite the source id in square brackets after each fact, like [grading.md#1].\n"
        "If the sources do not contain the answer, say \"I don't know\".\n\n"
        f"<sources>\n{context}\n</sources>\n\n"
        f"Question: {question}"
    )
