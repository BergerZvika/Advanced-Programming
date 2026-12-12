/*
 * rag.js — a line-by-line JavaScript port of lib/rag_core.py, used by index.html.
 * Same stopwords, tokenizer, chunker, TF-IDF formula and prompt as the Python code,
 * so the lab shows exactly what the lesson scripts compute.
 */
(function (root) {
  "use strict";

  const STOPWORDS = new Set(`
a an the and or but if of to in on at by for with from as is are was were be been
it its this that these those i you he she we they my your our their me him her us them
do does did can could may might will would should must not no so than then there here
what which who whom when where why how all any each every some such only own same very
up down out over under again about into through during before after above below
has have had having also just one two per
`.split(/\s+/).filter(Boolean));

  /** Lower-case words, drop stopwords, strip a plural 's' ('grades' -> 'grade'). */
  function tokenize(text) {
    const words = text.toLowerCase().match(/[a-z0-9]+/g) || [];
    const out = [];
    for (let w of words) {
      if (STOPWORDS.has(w)) continue;
      if (w.length > 3 && w.endsWith("s") && !w.endsWith("ss")) w = w.slice(0, -1);
      out.push(w);
    }
    return out;
  }

  const splitWords = (s) => s.split(/\s+/).filter(Boolean);   // Python str.split()

  /** Same algorithm as chunk_document(); extra field `overlapWords` is for display only. */
  function chunkDocument(name, text, maxWords = 80, overlap = 20) {
    const sections = [];
    let title = name, heading = name, buf = [];
    const lines = text.split(/\r?\n/);
    if (lines.length && lines[lines.length - 1] === "") lines.pop();   // splitlines()
    for (const line of lines) {
      if (line.startsWith("## ")) {
        if (buf.join("").trim()) sections.push([heading, buf.join("\n").trim()]);
        heading = `${title} > ${line.slice(3).trim()}`;
        buf = [];
      } else if (line.startsWith("# ")) {
        title = heading = line.slice(2).trim();
      } else {
        buf.push(line);
      }
    }
    if (buf.join("").trim()) sections.push([heading, buf.join("\n").trim()]);

    const chunks = [];
    for (const [heading, body] of sections) {
      const words = splitWords(body);
      const step = Math.max(1, maxWords - overlap);
      let start = 0;
      while (true) {
        const piece = words.slice(start, start + maxWords);
        chunks.push({
          id: `${name}#${chunks.length}`, doc: name, heading, text: piece.join(" "),
          overlapWords: start > 0 ? Math.min(Math.max(0, maxWords - step), piece.length) : 0,
        });
        if (start + maxWords >= words.length) break;
        start += step;
      }
    }
    return chunks;
  }

  class TfidfEmbedder {
    constructor() { this.vocab = new Map(); this.words = []; this.idf = []; }

    fit(texts) {
      const df = new Map();
      for (const t of texts) for (const w of new Set(tokenize(t))) df.set(w, (df.get(w) || 0) + 1);
      this.words = [...df.keys()].sort();
      this.vocab = new Map(this.words.map((w, i) => [w, i]));
      const n = texts.length;
      this.idf = this.words.map((w) => Math.log((1 + n) / (1 + df.get(w))) + 1);
      return this;
    }

    /** Sparse vector: Map(dimension index -> weight), L2-normalised. */
    embed(text) {
      const counts = new Map();
      for (const w of tokenize(text)) counts.set(w, (counts.get(w) || 0) + 1);
      const vec = new Map();
      for (const [w, c] of counts) if (this.vocab.has(w)) {
        const i = this.vocab.get(w);
        vec.set(i, c * this.idf[i]);
      }
      let norm = 0;
      for (const v of vec.values()) norm += v * v;
      norm = Math.sqrt(norm);
      if (norm) for (const [i, v] of vec) vec.set(i, v / norm);
      return vec;
    }
  }

  function dot(a, b) {
    let s = 0;
    const [small, big] = a.size <= b.size ? [a, b] : [b, a];
    for (const [i, v] of small) if (big.has(i)) s += v * big.get(i);
    return s;
  }

  function cosine(a, b) {
    const na = Math.sqrt(dot(a, a)), nb = Math.sqrt(dot(b, b));
    return na && nb ? dot(a, b) / (na * nb) : 0;
  }

  class VectorIndex {
    static build(docs, maxWords = 80, overlap = 20) {
      const idx = new VectorIndex();
      idx.chunks = [];
      for (const [name, text] of Object.entries(docs)) idx.chunks.push(...chunkDocument(name, text, maxWords, overlap));
      const texts = idx.chunks.map((c) => `${c.heading}. ${c.text}`);
      idx.embedder = new TfidfEmbedder().fit(texts);
      idx.vectors = texts.map((t) => idx.embedder.embed(t));
      return idx;
    }

    /** Top-k chunks with a positive score (ties keep document order, like a stable argsort). */
    search(query, k = 3) {
      const q = this.embedder.embed(query);
      return this.vectors
        .map((v, i) => ({ score: dot(v, q), chunk: this.chunks[i], i }))
        .sort((a, b) => b.score - a.score || a.i - b.i)
        .slice(0, k)
        .filter((h) => h.score > 0);
    }
  }

  /** The 'A' of RAG — identical text to build_rag_prompt() in rag_core.py. */
  function buildRagPrompt(question, hits) {
    const context = hits.map((h) =>
      `<source id="${h.chunk.id}" heading="${h.chunk.heading}">\n${h.chunk.text}\n</source>`).join("\n\n");
    return (
      "Answer the question using ONLY the sources below.\n" +
      "Cite the source id in square brackets after each fact, like [grading.md#1].\n" +
      "If the sources do not contain the answer, say \"I don't know\".\n\n" +
      `<sources>\n${context}\n</sources>\n\n` +
      `Question: ${question}`
    );
  }

  const api = { STOPWORDS, tokenize, chunkDocument, TfidfEmbedder, VectorIndex, cosine, dot, buildRagPrompt };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.RAG = api;
})(typeof window !== "undefined" ? window : globalThis);
