"""
serve_lab.py - open the interactive lab so it can talk to your local Ollama.

Ollama only answers web pages it trusts. A page served from http://localhost is trusted;
a file opened by double-click (file://) is not. This serves the lab folder on localhost
and opens the browser.

Run:  python serve_lab.py            (then press Ctrl+C to stop)
      python serve_lab.py 8123       (another port)

If the port is busy: when it is this lab already running (e.g. in another terminal), the
browser just opens it; otherwise the next free port is used.
"""
import functools
import http.server
import shutil
import subprocess
import sys
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
PAGE = "observability-factory-lab.html" if (ROOT / "observability-factory-lab.html").exists() else "index.html"


def url(port: int) -> str:
    return f"http://localhost:{port}/{PAGE}"


def open_browser(address: str) -> None:
    if shutil.which("explorer.exe"):                     # WSL: open the Windows browser
        subprocess.Popen(["explorer.exe", address], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        webbrowser.open(address)


def already_serving(port: int) -> bool:
    """True if this same lab is already served on the port (another serve_lab.py)."""
    try:
        with urllib.request.urlopen(url(port), timeout=2) as r:
            return r.status == 200 and b"Software Factory" in r.read(4000)
    except OSError:
        return False


handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
for port in range(PORT, PORT + 20):
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
        break
    except OSError:                                       # port in use
        if already_serving(port):
            print(f"The lab is already running at {url(port)} (another serve_lab.py). Opening it.")
            print("To stop that one: Ctrl+C in its terminal, or:  pkill -f serve_lab.py")
            open_browser(url(port))
            sys.exit(0)
        print(f"Port {port} is used by another program, trying {port + 1}...")
else:
    sys.exit(f"No free port between {PORT} and {PORT + 19}. Try: python serve_lab.py 9123")

with server:
    print(f"Lab: {url(port)}\nOllama must be running (the page finds it at http://localhost:11434). Ctrl+C to stop.")
    open_browser(url(port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
