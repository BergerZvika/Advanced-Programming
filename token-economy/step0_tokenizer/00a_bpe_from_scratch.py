"""
Step 0a - How a tokenizer is made: Byte Pair Encoding (BPE), from scratch.

Every modern LLM tokenizer (GPT, Claude, Llama, Gemini) is built the same simple way:

  1. Start from BYTES. Any text is a list of UTF-8 bytes: 256 possible "tokens", nothing is ever unknown.
     An English letter is 1 byte; a Hebrew letter is 2; an emoji is 4.
  2. Count every pair of neighbouring tokens in a big training text.
  3. MERGE the most frequent pair into one new token ("t"+"h" -> "th"), and write the merge down.
  4. Repeat thousands of times. llama3.2 did it 280,147 times and ended with 128,256 tokens.

To tokenize new text you replay the merges, in the same order. Whatever was common in the
training text becomes ONE token; whatever was rare stays as small pieces - that is why the
language, the spelling and even the spaces change what you pay.

Here we train a tiny tokenizer on the course handbook (5 KB of English) with only the standard library.

Run:  python step0_tokenizer/00a_bpe_from_scratch.py [number of merges]
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
from results import save  # noqa: E402

MERGES = int(sys.argv[1]) if len(sys.argv) > 1 else 400
# Split into words first (a space stays glued to the word after it), so merges never cross a word boundary.
SPLIT = re.compile(r" ?[^\W\d_]+| ?\d{1,3}| ?[^\s\w]+|\s+")


def show(tok: bytes) -> str:
    """A token as text; a piece of a multi-byte letter is shown as its hex byte, like <d7>."""
    try:
        return tok.decode("utf-8")
    except UnicodeDecodeError:
        return "".join(chr(b) if b < 128 else f"<{b:02x}>" for b in tok)


def words_of(text: str) -> Counter:
    return Counter(tuple(bytes([b]) for b in w.encode("utf-8")) for w in SPLIT.findall(text))


def merge_word(word: tuple, pair: tuple) -> tuple:
    out, i = [], 0
    while i < len(word):
        if i + 1 < len(word) and (word[i], word[i + 1]) == pair:
            out.append(word[i] + word[i + 1])
            i += 2
        else:
            out.append(word[i])
            i += 1
    return tuple(out)


def train(text: str, n: int) -> tuple[list, list]:
    """Learn n merges. Returns the merges (pair, count) and the corpus size in tokens after each one."""
    words = words_of(text)
    merges, sizes = [], [sum(len(w) * c for w, c in words.items())]
    for _ in range(n):
        pairs = Counter()
        for w, c in words.items():
            for a, b in zip(w, w[1:]):
                pairs[(a, b)] += c
        if not pairs:
            break
        best, count = pairs.most_common(1)[0]
        merges.append((best, count))
        words = Counter({merge_word(w, best): c for w, c in words.items()})
        sizes.append(sum(len(w) * c for w, c in words.items()))
    return merges, sizes


def encode(text: str, merges: list, upto: int | None = None) -> list[bytes]:
    """Tokenize: split into words, start from bytes, replay the merges in the order they were learned."""
    rank = {pair: i for i, (pair, _) in enumerate(merges[:upto])}
    out = []
    for w in SPLIT.findall(text):
        word = tuple(bytes([b]) for b in w.encode("utf-8"))
        while len(word) > 1:
            pair = min(zip(word, word[1:]), key=lambda p: rank.get(p, 1e9))
            if pair not in rank:
                break
            word = merge_word(word, pair)
        out += word
    return out


if __name__ == "__main__":
    corpus = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "data" / "handbook").glob("*.md")))
    print(f"   Training text: the course handbook, {len(corpus):,} characters, {len(corpus.encode()):,} bytes.")
    print(f"   Start: 256 byte tokens. Learning {MERGES} merges ...\n")
    merges, sizes = train(corpus, MERGES)

    print("   The first 20 merges (most frequent pair first):")
    for i, ((a, b), c) in enumerate(merges[:20], 1):
        print(f"   {i:>4}. {show(a)!r:>10} + {show(b)!r:<10} -> {show(a + b)!r:<14} seen {c:>4} times")

    word = " points"
    print(f"\n   Replaying the merges on {word!r}, one step at a time:")
    seen, steps = None, []
    for k in range(len(merges) + 1):
        pieces = encode(word, merges, k)
        if pieces != seen:
            steps.append({"merges": k, "pieces": [show(p) for p in pieces]})
            print(f"   after {k:>4} merges: {' | '.join(show(p) for p in pieces)}")
            seen = pieces

    curve = [{"merges": k, "tokens": s} for k, s in enumerate(sizes) if k % 10 == 0 or k == len(sizes) - 1]
    print(f"\n   The handbook: {sizes[0]:,} tokens with bytes only -> {sizes[-1]:,} tokens after {len(merges)} merges "
          f"({sizes[0] / sizes[-1]:.1f}x shorter).")

    tests = [("English, from the handbook", "Late work loses points for every day."),
             ("English, new words", "Photosynthesis converts sunlight into chemical energy."),
             ("Hebrew", "עבודה שמוגשת באיחור מאבדת נקודות."),
             ("A number", "Room 2024, ext. 31415")]
    print("\n   Our tiny tokenizer on new text:")
    samples = []
    for name, text in tests:
        pieces = encode(text, merges)
        samples.append({"name": name, "text": text, "bytes": len(text.encode()), "pieces": [show(p) for p in pieces]})
        print(f"   {name:28} {len(text.encode()):>3} bytes -> {len(pieces):>3} tokens: {' | '.join(show(p) for p in pieces)[:150]}")
    print("\n   Words the training text used a lot became whole tokens. New English words split into familiar")
    print("   pieces. Hebrew never appeared in the training text, so it stays raw bytes: 2 tokens per letter.")
    save("00a_bpe_from_scratch", {"corpus_chars": len(corpus), "corpus_bytes": len(corpus.encode()),
                                  "merges": [{"a": show(a), "b": show(b), "count": c} for (a, b), c in merges[:40]],
                                  "n_merges": len(merges), "curve": curve, "steps": steps, "word": word, "samples": samples})
