/*
 * prod.js - JavaScript port of step12_production/*.py for the lab's "Production" tab.
 * Same cases, graders, BM25, topic toy, RRF, permission filters and cost model as Python.
 * Works in the browser (window.PROD) and in Node (require) for parity tests.
 */
(function (root) {
  "use strict";
  const R = root.RAG || (typeof require !== "undefined" ? require("./rag.js") : null);

  /* ---------------------------------------------------------- 12a answer eval */
  const CASES = [
    ["How many points do I lose per late day?", ["5 points"], "deadlines.md"],
    ["What is the minimum exam grade to pass?", ["55"], "grading.md"],
    ["Where is the Moed A exam?", ["kaplan", "201"], "exams.md"],
    ["When is Moed B?", ["7 april 2027"], "exams.md"],
    ["Can I bring a calculator to the exam?", ["calculators", "not allowed"], "exams.md"],
    ["How many students are in a final project team?", ["2 or 3"], "projects.md"],
    ["When is the test?", ["10 march 2027"], "exams.md"],
    ["What is on the cafeteria menu?", [], null],
    ["Who won the football world cup?", [], null],
  ];
  function answer(index, question, threshold) {
    const hits = index.search(question, 3);
    const ids = hits.map((h) => h.chunk.id);
    if (!hits.length || hits[0].score < threshold) return { text: "I don't know: the handbook does not say.", ids, hits };
    return { text: `${hits[0].chunk.text.slice(0, 220)} [${hits[0].chunk.id}]`, ids, hits };
  }
  function grade(text, retrieved, must, doc) {
    const cited = [...text.matchAll(/\[([\w.-]+#\d+)\]/g)].map((m) => m[1]);
    const low = text.toLowerCase();
    if (doc === null) return { abstain: low.includes("don't know") || low.includes("do not know") };
    return {
      cited: cited.length > 0 && cited.every((c) => retrieved.includes(c)),
      source: cited.some((c) => c.startsWith(doc + "#")),
      correct: must.every((f) => low.includes(f)),
    };
  }

  /* ------------------------------------------------------- 12c hybrid search */
  class BM25 {
    constructor(texts, k1 = 1.5, b = 0.75) {
      const count = (t) => { const m = new Map(); for (const w of R.tokenize(t)) m.set(w, (m.get(w) || 0) + 1); return m; };
      this.docs = texts.map(count);
      this.len = this.docs.map((d) => [...d.values()].reduce((a, x) => a + x, 0));
      this.avg = this.len.reduce((a, x) => a + x, 0) / this.len.length;
      const df = new Map();
      for (const d of this.docs) for (const w of d.keys()) df.set(w, (df.get(w) || 0) + 1);
      const n = texts.length;
      this.idf = new Map([...df].map(([w, f]) => [w, Math.log(1 + (n - f + 0.5) / (f + 0.5))]));
      this.k1 = k1; this.b = b;
    }
    scores(query) {
      const q = R.tokenize(query);
      return this.docs.map((d, j) => {
        let s = 0;
        for (const w of q) {
          const tf = d.get(w) || 0;
          s += (this.idf.get(w) || 0) * tf * (this.k1 + 1) / (tf + this.k1 * (1 - this.b + this.b * this.len[j] / this.avg));
        }
        return s;
      });
    }
  }
  const TOPICS = {
    EXAM: "exam test quiz moed",
    GRADE: "grade score mark pass fail point percent worth weight",
    TIME: "late due deadline day date when thursday sunday monday wednesday january february march april december hour time",
    SUBMIT: "submit submission push tag pipeline git gitlab hand",
    STAFF: "lecturer teacher professor ta assistant staff office responsible forum email",
    PLACE: "room hall building where zoom",
    HONESTY: "integrity cheat cheating plagiarism copy ai claude oral explain",
    PROJECT: "project team teammate demo deliverable",
    SETUP: "install pip python venv environment docker node setup error",
    BRING: "bring allowed calculator laptop phone note book",
    LAB: "lab homework assignment exercise",
  };
  const TOPIC_OF = new Map(Object.entries(TOPICS).flatMap(([t, ws]) => ws.split(" ").map((w) => [w, t])));
  const toTopics = (text) => R.tokenize(text).filter((w) => TOPIC_OF.has(w)).map((w) => TOPIC_OF.get(w)).join(" ");
  // Python sorts with a stable argsort on -score: ties keep chunk order.
  const rank = (scores) => scores.map((s, i) => [s, i]).filter(([s]) => s > 0).sort((a, b) => b[0] - a[0] || a[1] - b[1]).map(([, i]) => i);

  function buildHybrid(index) {
    const texts = index.chunks.map((c) => `${c.heading}. ${c.text}`);
    const bm25 = new BM25(texts);
    // Topic texts contain only upper-case topic names; tokenize() lower-cases them, which is fine.
    const semEmb = new R.TfidfEmbedder().fit(texts.map(toTopics));
    const semVecs = texts.map((t) => semEmb.embed(toTopics(t)));
    const keyword = (q) => rank(bm25.scores(q));
    const semantic = (q) => { const v = semEmb.embed(toTopics(q)); return rank(semVecs.map((x) => R.dot(x, v))); };
    const hybrid = (q) => rrf([keyword(q), semantic(q)]);
    return { keyword, semantic, hybrid, bm25 };
  }
  // Reciprocal Rank Fusion of several rankings (lists of chunk numbers, best first).
  function rrf(rankings, c = 60) {
    const fused = new Map();
    for (const r of rankings) r.forEach((i, pos) => fused.set(i, (fused.get(i) || 0) + 1 / (c + pos + 1)));
    // Counter.most_common: by score, ties in first-insertion order
    const order = [...fused.keys()];
    return order.map((i, k) => [fused.get(i), k, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).map((x) => x[2]);
  }
  const HYBRID_TESTS = [
    ["When is the test?", "exams.md"], ["What score do I need on the quiz to pass?", "grading.md"],
    ["Is plagiarism punished?", "integrity.md"], ["When is the homework due?", "deadlines.md"],
    ["Who is Yael Mizrahi?", "office_hours.md"], ["When is Dr. Levi available?", "office_hours.md"],
    ["Where is hall 105?", "exams.md"], ["How many points do I lose per late day?", "deadlines.md"],
  ];

  /* --------------------------------------------------------- 12b permissions */
  function permissionSearch(index, audience, query, k, roles, mode) {
    const q = index.embedder.embed(query);
    const all = index.vectors.map((v, i) => ({ score: R.dot(v, q), chunk: index.chunks[i], i }));
    const top = (arr) => arr.sort((a, b) => b.score - a.score || a.i - b.i).slice(0, k).filter((h) => h.score > 0);
    if (mode === "none") return top(all);
    if (mode === "after") return top(all).filter((h) => roles.includes(audience[h.chunk.doc]));
    return top(all.map((h) => (roles.includes(audience[h.chunk.doc]) ? h : { ...h, score: -1 })));
  }

  /* -------------------------------------------------------- 12d cost model */
  // Token sizes of one request (system prompt, the 5 tool definitions, retrieved passages...).
  const SIZES = { SYSTEM: 400, TOOLS: 900, RETRIEVED: 330, QUESTION: 25, ANSWER: 150 };
  // A local model re-sends the whole conversation each turn. "read" = tokens the model must
  // actually process: with the prefix cache only what is new since the last request.
  function conversation(turns, cache, windowTurns, retrieved = SIZES.RETRIEVED) {
    const { SYSTEM, TOOLS, QUESTION, ANSWER } = SIZES;
    const history = [], rows = [];
    for (let t = 1; t <= turns; t++) {
      const kept = windowTurns ? history.slice(-windowTurns) : history;
      const prefix = SYSTEM + TOOLS + kept.reduce((a, x) => a + x, 0);
      const fresh = QUESTION + retrieved;
      const prefixSame = t > 1 && (!windowTurns || history.length < windowTurns);
      // with the cache, the previous answer and the new question are new; everything before is reused
      const read = cache && prefixSame ? ANSWER + fresh : prefix + fresh;
      rows.push({ turn: t, input: prefix + fresh, read });
      history.push(QUESTION + retrieved + ANSWER);
    }
    return rows;
  }

  const api = { CASES, answer, grade, BM25, TOPICS, toTopics, buildHybrid, rank, rrf, HYBRID_TESTS, permissionSearch, SIZES, conversation };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.PROD = api;
})(typeof window !== "undefined" ? window : globalThis);
