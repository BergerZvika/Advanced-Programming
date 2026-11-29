#!/usr/bin/env python3
"""Local runner for the Lean lab.

Serves the labs folder and runs your local `lean` on the code in the
editor when you press Run, so edits are checked for real:

    ./serve.sh            (or: python3 serve.py [port])
    open http://127.0.0.1:8765/lean/

Safety: Lean programs can do anything your user account can do, so the
runner only listens on 127.0.0.1 and only accepts requests from its own
page (Host and Origin must be this server, plus a custom header), so other
websites open in your browser cannot send it code.
"""
import http.server, json, os, re, shutil, subprocess, sys, tempfile

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the labs folder
LEAN = shutil.which('lean') or os.path.expanduser('~/.elan/bin/lean')
TIMEOUT = 60
ALLOWED = {f'127.0.0.1:{PORT}', f'localhost:{PORT}'}


def lean_version():
    try:
        out = subprocess.run([LEAN, '--version'], capture_output=True, text=True, timeout=30).stdout
        return re.search(r'version ([\d.]+)', out).group(1)
    except Exception:
        return '?'


def lean_json(code):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'Main.lean')
        open(path, 'w').write(code)
        p = subprocess.run([LEAN, '--json', path], capture_output=True, text=True, timeout=TIMEOUT, cwd=d)
    msgs = []
    for line in p.stdout.splitlines():
        line = line.strip()
        if not line.startswith('{'):
            continue
        m = json.loads(line)
        text = re.sub(r'\nbacktrace:[\s\S]*$', '', m['data'])
        msgs.append(dict(sev=m['severity'], line=m['pos']['line'], col=m['pos']['column'],
                         endLine=(m.get('endPos') or m['pos'])['line'], kind=m.get('kind', ''), text=text))
    return msgs


def lean_run(code, args, stdin):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'Main.lean')
        open(path, 'w').write(code)
        p = subprocess.run([LEAN, '--run', path, *args], input=stdin, capture_output=True, text=True, timeout=TIMEOUT, cwd=d)
    return dict(stdout=p.stdout, stderr=p.stderr.replace(path, 'Main.lean'), code=p.returncode, args=args, stdin=stdin)


# --- goals after each tactic: a copy of the file with trace_state after every tactic line
def _indent(l): return len(l) - len(l.lstrip(' '))
def _col(l): return _indent(l) + (2 if l.lstrip(' ').startswith('· ') else 0)

def traced(code):
    lines = code.split('\n')
    out, origin = [], {}
    i = 0
    while i < len(lines):
        l = lines[i]
        out.append(l)
        if l.rstrip().endswith(' by') or l.strip() == 'by':
            base = _indent(l)
            if base > 0 and i + 1 < len(lines) and _indent(lines[i + 1]) < base:
                base = 0
            j, block = i + 1, []
            while j < len(lines) and lines[j].strip() and _indent(lines[j]) > base:
                block.append(j); j += 1
            if block:
                out.append(' ' * _col(lines[block[0]]) + 'trace_state'); origin[len(out)] = ('before', i + 1)
            for k, bj in enumerate(block):
                bl = lines[bj]; out.append(bl); s = bl.strip()
                nxt = lines[block[k + 1]] if k + 1 < len(block) else None
                if s.endswith(' with') or s.startswith('|'):
                    if s.startswith('|') and s.endswith('=>') and nxt is not None and _indent(nxt) > _indent(bl):
                        out.append(' ' * _col(nxt) + 'trace_state'); origin[len(out)] = ('after', bj + 1)
                    continue
                if nxt is not None and nxt.strip().startswith('|'):
                    continue
                col = _col(bl)
                if nxt is not None and _indent(nxt) > _indent(bl) and not nxt.strip().startswith('·'):
                    col = _col(nxt)
                out.append(' ' * col + 'trace_state'); origin[len(out)] = ('after', bj + 1)
            i = j
            continue
        i += 1
    return '\n'.join(out), origin


def check(code, run=None):
    msgs = lean_json(code)
    res = dict(msgs=[m for m in msgs if m['kind'] != 'trace'], goals=[], run=None)
    if re.search(r'\bby\s*$', code, re.M):
        tcode, origin = traced(code)
        if origin:
            tm = lean_json(tcode)
            same = sorted(m['text'] for m in tm if m['sev'] == 'error') == sorted(m['text'] for m in msgs if m['sev'] == 'error')
            if same:
                res['goals'] = [dict(when=origin[m['line']][0], line=origin[m['line']][1], text=m['text'])
                                for m in tm if m['kind'] == 'trace' and m['line'] in origin]
    if run is not None and re.search(r'^def main\b', code, re.M) and not any(m['sev'] == 'error' for m in msgs):
        res['run'] = lean_run(code, [str(a) for a in run.get('args', [])], str(run.get('stdin', '')))
    return res


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        if self.path.startswith('/api/'):
            sys.stderr.write('  %s %s\n' % (self.command, self.path))

    def _host_ok(self):
        return self.headers.get('Host', '') in ALLOWED

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._host_ok():
            return self._json(403, dict(error='bad host'))
        if self.path == '/api/lean/ping':
            if self.headers.get('X-Lean-Lab') != '1':
                return self._json(403, dict(error='forbidden'))
            return self._json(200, dict(ok=True, version=VERSION))
        return super().do_GET()

    def do_POST(self):
        origin = self.headers.get('Origin')
        if (not self._host_ok() or self.path != '/api/lean/run' or self.headers.get('X-Lean-Lab') != '1'
                or (origin is not None and origin.split('://', 1)[-1] not in ALLOWED)):
            return self._json(403, dict(error='forbidden'))
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if n > 200_000:
                return self._json(413, dict(error='file too large'))
            req = json.loads(self.rfile.read(n) or b'{}')
            res = check(str(req.get('code', '')), req.get('run'))
            res['version'] = VERSION
            self._json(200, res)
        except subprocess.TimeoutExpired:
            self._json(200, dict(version=VERSION, goals=[], run=None, msgs=[dict(sev='error', line=1, col=0, endLine=1, kind='timeout',
                                 text=f'Lean did not finish within {TIMEOUT} seconds (an endless loop, or a very slow proof?).')]))
        except Exception as e:
            self._json(500, dict(error=str(e)))


if __name__ == '__main__':
    if not os.path.exists(LEAN):
        sys.exit('lean not found. Install it with elan: curl https://elan.lean-lang.org/elan-init.sh -sSf | sh')
    VERSION = lean_version()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    print(f'Lean lab runner — Lean {VERSION}')
    print(f'  open  http://127.0.0.1:{PORT}/lean/')
    print('  (Ctrl+C to stop)')
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
