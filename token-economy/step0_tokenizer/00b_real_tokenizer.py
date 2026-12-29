"""
Step 0b - The real tokenizer of our model, llama3.2, run in 60 lines of Python.

Ollama keeps the model's tokenizer inside the model file: its 128,256 tokens and its 280,147 merges,
in order. 'ollama show --verbose' (the /api/show endpoint) hands them out, so we can run the
exact algorithm of step 0a with the real merges, and check our count against the model's own.

What the real tokenizer adds to step 0a:
  - a pre-split rule (a regular expression): words with their leading space, numbers in groups
    of up to 3 digits, punctuation, runs of spaces;
  - each byte is written as a printable character, so a token can be shown as text: the space
    is written as U+0120 (a G with a dot) and a newline as U+010A (a C with a dot);
  - special tokens such as <|begin_of_text|>, which the chat template adds around every message.

Run:  python step0_tokenizer/00b_real_tokenizer.py ["your own text"]
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
import llm  # noqa: E402
from results import save  # noqa: E402

CACHE = ROOT / "data" / "cache" / f"{llm.MODEL.replace(':', '_')}_tokenizer.json"
# llama3's pre-split rule, written for Python's re module (it has no \p{L}: [^\W\d_] is "a letter").
SPLIT = re.compile(r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|(?:[^\r\n\w]|_)?[^\W\d_]+|\d{1,3}| ?(?:[^\s\w]|_)+[\r\n]*"
                   r"|\s*[\r\n]+|\s+(?!\S)|\s+")
HEBREW = re.compile(f"[{chr(0x5D0)}-{chr(0x5EA)}]")     # the Hebrew letters alef to tav


def byte_chars() -> dict[int, str]:
    """GPT-2's trick: give each of the 256 bytes a printable character (space -> U+0120, newline -> U+010A)."""
    keep = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    extra = [b for b in range(256) if b not in keep]
    return {**{b: chr(b) for b in keep}, **{b: chr(256 + i) for i, b in enumerate(extra)}}


B2C = byte_chars()
C2B = {c: b for b, c in B2C.items()}


def load() -> tuple[list[str], dict]:
    """The model's vocabulary and merges, asked from Ollama once and then kept in data/cache/."""
    if not CACHE.exists():
        host = llm.host()
        if not host:
            sys.exit("   This step needs Ollama once, to read the tokenizer out of the model file.")
        req = urllib.request.Request(f"{host}/api/show", data=json.dumps({"model": llm.MODEL, "verbose": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        info = json.loads(urllib.request.urlopen(req, timeout=300).read())["model_info"]
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps({"tokens": info["tokenizer.ggml.tokens"], "merges": info["tokenizer.ggml.merges"]}))
    data = json.loads(CACHE.read_text())
    return data["tokens"], {tuple(m.split(" ")): i for i, m in enumerate(data["merges"])}


def encode(text: str, ids: dict, rank: dict) -> list[int]:
    """Split, turn each chunk into byte characters, then merge the pair with the LOWEST rank until none is left."""
    out = []
    for chunk in SPLIT.findall(text):
        word = [B2C[b] for b in chunk.encode("utf-8")]
        while len(word) > 1:
            best = min(range(len(word) - 1), key=lambda i: rank.get((word[i], word[i + 1]), 1e9))
            if (word[best], word[best + 1]) not in rank:
                break
            word[best:best + 2] = [word[best] + word[best + 1]]
        out += [ids[w] for w in word]
    return out


def as_text(token: str) -> str:
    """A token back to readable text; a piece of a letter shows as its hex byte, like <d7>."""
    raw = bytes(C2B[c] for c in token if c in C2B)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return "".join(chr(b) if b < 128 else f"<{b:02x}>" for b in raw)


SAMPLES = [
    ("English", "Late work loses 5 points for every day it is late."),
    ("Hebrew", "עבודה שמוגשת באיחור מאבדת 5 נקודות על כל יום."),
    ("Spaces and case", "late Late LATE  late"),
    ("Numbers", "1234567 + 3.14159 = 1234570.14159"),
    ("Code", "def late_penalty(days):\n    return min(days, 3) * 5"),
    ("Emoji", "great job 🎉👍"),
    ("A rare word", "Pneumonoultramicroscopic"),
]

if __name__ == "__main__":
    print(llm.mode_banner(), "\n")
    if len(sys.argv) > 1:
        SAMPLES = [("your text", " ".join(sys.argv[1:]))]
    vocab, rank = load()
    ids = {t: i for i, t in enumerate(vocab)}
    hebrew = sum(1 for t in vocab[:128000] if HEBREW.search(as_text(t)))
    latin = sum(1 for t in vocab[:128000] if re.fullmatch(r" ?[A-Za-z]+", as_text(t)))
    print(f"   {llm.MODEL}: {len(vocab):,} tokens ({len(vocab) - 128000} special), {len(rank):,} merges.")
    print(f"   Tokens made of English letters: {latin:,}.  Tokens with a Hebrew letter: {hebrew:,}.")
    print(f"   The first merges:  {', '.join(repr(as_text(a + b)) for (a, b) in list(rank)[:8])}")
    print("   (runs of spaces came first: the training text had a lot of indented code)\n")

    rows = []
    for name, text in SAMPLES:
        tok = encode(text, ids, rank)
        model = llm.count_tokens(text) if llm.online() else None
        pieces = [{"id": i, "text": as_text(vocab[i])} for i in tok]
        rows.append({"name": name, "text": text, "chars": len(text), "bytes": len(text.encode()), "tokens": len(tok),
                     "model_count": model, "pieces": pieces})
        check = "" if model is None else ("  = the model's own count" if model == len(tok) else f"  (the model counted {model})")
        print(f"   {name}: {len(text)} characters, {len(text.encode())} bytes -> {len(tok)} tokens{check}")
        print("      " + " | ".join(p["text"].replace("\n", "\\n") for p in pieces))
        print("      ids: " + " ".join(str(p["id"]) for p in pieces)[:110] + "\n")
    print("   What to notice:")
    print("   - The space belongs to the NEXT word: ' late' is one token, 'late' is another, 'Late' and 'LATE' others.")
    print("   - Numbers are cut into groups of up to 3 digits (and a digit never takes the space before it),")
    print("     so the model never sees 1234567 as one number - one reason LLMs are bad at arithmetic.")
    print("   - Hebrew words are cut into short pieces: fewer Hebrew tokens were learned, so more pieces per word.")
    print("   - The model only ever sees the ids. Everything you pay for is the length of that list.")
    save("00b_real_tokenizer", {"vocab": len(vocab), "merges": len(rank), "latin_tokens": latin, "hebrew_tokens": hebrew,
                                "samples": rows})
