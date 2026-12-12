/* ollama.js - talk to a local Ollama server from the browser (same calls as lib/llm.py).
 *
 *   POST /api/chat   {model, messages, tools?, stream, options}  -> {message, prompt_eval_count, ...}
 *   POST /api/embed  {model, input: [texts]}                     -> {embeddings: [[...]]}
 *   GET  /api/tags                                               -> {models: [{name}]}
 *
 * Ollama only answers pages it trusts (CORS). Pages served from http://localhost are trusted by
 * default; a file opened by double-click has the origin "null" and is refused. Either serve the
 * lab (python serve_lab.py) or start Ollama with OLLAMA_ORIGINS=* .
 * A page on a website (e.g. GitHub Pages) is refused too, unless OLLAMA_ORIGINS names that site.
 */
(function (root) {
  "use strict";
  const KEY = "ollamaSettings";
  const defaults = { host: "http://localhost:11434", model: "llama3.2:3b", embedModel: "nomic-embed-text" };
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { /* storage blocked */ }

  /* The exact command to serve this page, worked out from where the file is on disk. */
  function fileHelp() {
    const path = decodeURIComponent(location.pathname);
    const dir = path.slice(0, path.lastIndexOf("/")) || "/";
    const page = path.slice(path.lastIndexOf("/") + 1);
    let where, cmd, windows = true;
    if (/^wsl(\.localhost|\$)$/i.test(location.host)) {          // \\wsl.localhost\Ubuntu\home\...
      const parts = dir.split("/").filter(Boolean);               // [distro, "home", ...]
      where = `In a WSL terminal (${parts[0]}):`;
      cmd = `cd '/${parts.slice(1).join("/")}' && python3 serve_lab.py`;
    } else if (/^\/[A-Za-z]:\//.test(path)) {                     // C:/Users/...
      where = "In PowerShell:";
      cmd = `cd "${dir.slice(1).replace(/\//g, "\\")}"; python serve_lab.py`;
    } else {                                                      // Linux or macOS
      where = "In a terminal:";
      cmd = `cd '${dir}' && python3 serve_lab.py`;
      windows = false;
    }
    return [
      'This page was opened as a file (file://), and Ollama refuses pages from files (origin "null").',
      `Fix: serve it on localhost. ${where}`,
      `    ${cmd}`,
      `Your browser then opens http://localhost:8000/${page} (Ctrl+C in the terminal stops it).`,
      windows
        ? 'Or (less safe: lets every website use your Ollama): in PowerShell run  setx OLLAMA_ORIGINS "*"  then quit Ollama from the tray icon and start it again.'
        : 'Or (less safe: lets every website use your Ollama): restart Ollama with  OLLAMA_ORIGINS="*" ollama serve',
    ].join("\n");
  }

  /* The page is on a website (e.g. GitHub Pages): Ollama must be told to trust that site. */
  function siteHelp(reason) {
    const site = location.origin, win = /Windows/i.test(navigator.userAgent);
    return [
      `Could not reach Ollama on this computer (${reason}).`,
      "1. Install Ollama (ollama.com), then:  ollama pull llama3.2:3b   and   ollama pull nomic-embed-text",
      `2. Let this site talk to it. ${win ? "In PowerShell:" : "In a terminal:"}`,
      win ? `    setx OLLAMA_ORIGINS "${site}"     then quit Ollama from the tray icon and start it again`
          : `    OLLAMA_ORIGINS="${site}" ollama serve`,
      "3. Press Connect. If the browser asks to access devices on your local network, allow it.",
      "Everything runs on your own computer: free, and nothing leaves it.",
    ].join("\n");
  }
  const LOCAL = /^(localhost|127\.0\.0\.1|\[::1\])$/;

  const O = {
    settings: { ...defaults, ...saved },
    state: "unknown",          // unknown | checking | online | offline
    models: [],
    error: "",
    listeners: [],
    // temperature 0 + seed: the same question gives the same answer, as in lib/llm.py
    options: { temperature: 0, seed: 42, num_ctx: 8192 },

    save() { try { localStorage.setItem(KEY, JSON.stringify(this.settings)); } catch (e) { /* ignore */ } },
    onChange(fn) { this.listeners.push(fn); },
    emit() { this.listeners.forEach((fn) => { try { fn(this); } catch (e) { console.error(e); } }); },
    get online() { return this.state === "online" && this.hasModel(this.settings.model); },
    get embedOnline() { return this.state === "online" && this.hasModel(this.settings.embedModel); },
    hasModel(name) { return this.models.some((m) => m === name || m.split(":")[0] === name); },

    async check() {
      this.state = "checking"; this.error = ""; this.emit();
      try {
        const r = await fetch(this.settings.host.replace(/\/$/, "") + "/api/tags", { signal: AbortSignal.timeout(4000) });
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        this.models = ((await r.json()).models || []).map((m) => m.name);
        this.state = "online";
      } catch (e) {
        this.state = "offline"; this.models = [];
        this.error = location.protocol === "file:"
          ? fileHelp()
          : !LOCAL.test(location.hostname) && /localhost|127\.0\.0\.1/.test(this.settings.host)
            ? siteHelp(e.message || e)
            : `Could not reach ${this.settings.host} (${e.message || e}). Is Ollama running?`;
      }
      this.emit();
      return this.state === "online";
    },

    async post(path, body, signal) {
      const r = await fetch(this.settings.host.replace(/\/$/, "") + path, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal,
      });
      if (!r.ok) throw new Error(`${path}: HTTP ${r.status} ${await r.text()}`);
      return r;
    },

    /* One chat request. Returns the whole response: {message, prompt_eval_count, eval_count, ...durations}. */
    async chat(messages, { tools, options, signal } = {}) {
      const body = { model: this.settings.model, messages, stream: false, options: { ...this.options, ...options }, keep_alive: "10m" };
      if (tools) body.tools = tools;
      return (await this.post("/api/chat", body, signal)).json();
    },

    /* Streaming chat: calls onPiece(text) for every piece; resolves with the final stats object. */
    async stream(messages, onPiece, { options, signal } = {}) {
      const body = { model: this.settings.model, messages, stream: true, options: { ...this.options, ...options }, keep_alive: "10m" };
      const r = await this.post("/api/chat", body, signal);
      const reader = r.body.getReader(), dec = new TextDecoder();
      let buf = "", last = {};
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let nl;
        while ((nl = buf.indexOf("\n")) >= 0) {              // one JSON object per line
          const line = buf.slice(0, nl).trim(); buf = buf.slice(nl + 1);
          if (!line) continue;
          const part = JSON.parse(line);
          if (part.message && part.message.content) onPiece(part.message.content);
          if (part.done) last = part;
        }
      }
      return last;
    },

    async embed(texts, signal) {
      const r = await this.post("/api/embed", { model: this.settings.embedModel, input: texts, keep_alive: "10m" }, signal);
      return (await r.json()).embeddings;
    },

    /* human-readable numbers from a response */
    stats(res) {
      const s = (ns) => (ns || 0) / 1e9;
      return {
        read: res.prompt_eval_count || 0, readSec: s(res.prompt_eval_duration),
        wrote: res.eval_count || 0, writeSec: s(res.eval_duration), loadSec: s(res.load_duration), totalSec: s(res.total_duration),
      };
    },
    statsLine(res) {
      const t = this.stats(res);
      return `read ${t.read} tokens in ${t.readSec.toFixed(1)}s · wrote ${t.wrote} tokens in ${t.writeSec.toFixed(1)}s` +
        (t.loadSec > 1 ? ` · loading the model ${t.loadSec.toFixed(1)}s` : "");
    },
  };
  root.OLLAMA = O;
})(window);
