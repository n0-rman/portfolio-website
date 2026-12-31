#!/usr/bin/env python3
"""Local server of the portfolio. It needs nothing but Python:

    python3 server.py            then open http://localhost:8001

The forecaster and the backtester are a program of their own, fx-strategy-builder. Everything under /fx/ is handed on to it,
so that the desktop can show it in a window. While it is not running, the desktop says so.

Optional settings (environment variables):
    PORT=8001
    FX_PORT=8000                 where fx-strategy-builder listens
    EDIT_DETAILS=1               switches on the window "My details", to change the address, own words, CV and photos
"""
import json, os, traceback
from functools import partial
from http.client import HTTPConnection, HTTPException
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tools import details

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", 8001))
FX_PORT = int(os.environ.get("FX_PORT", 8000))
EDIT = os.environ.get("EDIT_DETAILS") == "1"
MAX_BODY = 40_000_000
HOSTS = {"localhost", "127.0.0.1"}
PUBLIC = {"index.html", "desktop", "me.webp"}


class Handler(SimpleHTTPRequestHandler):
    """Only answers this computer, and only shows the site itself: a web page open in another tab must not be able to
    change the owner's details, start work in the FX tools or read the Git history."""

    def parse_request(self):                            # runs before every method
        if not super().parse_request():
            return False
        if self.headers.get("Host", "").rsplit(":", 1)[0] in HOSTS:
            return True
        self.send_error(403, f"Open this site at http://localhost:{PORT}")
        return False

    def send_head(self):                                # GET and HEAD of files; the resolved path decides, so ../ cannot help
        path = Path(self.translate_path(self.path))
        top = path.relative_to(self.directory).parts[:1]
        try:
            if (top and top[0] not in PUBLIC) or (top and path.is_dir()):
                return self.send_error(404)
            return super().send_head()
        except (OSError, ValueError):                   # too long a name, or one with a zero byte: the system does not even look
            return self.send_error(404)

    def end_headers(self):
        if not self.path.startswith("/fx/"):            # the FX tools say themselves what a browser may keep
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def reply(self, code, obj, headers=()):
        data = json.dumps(obj, allow_nan=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for header in headers:
            self.send_header(*header)
        self.end_headers()
        self.wfile.write(data)

    def answer(self, work):
        """Runs `work`, which sends its own reply, or sends what went wrong in it."""
        try:
            work()
        except ValueError as e:
            self.reply(400, {"error": str(e)})
        except ConnectionError:                         # the page was closed before its answer came
            pass
        except Exception as e:
            traceback.print_exc()
            self.reply(500, {"error": f"{type(e).__name__}: {e}"})

    def body(self):
        size = int(self.headers.get("Content-Length") or 0)
        if not 0 <= size <= MAX_BODY:
            raise ValueError("That request is too large.")
        return self.rfile.read(size)

    def texts(self):
        """The header tells the page to offer the window "My details"."""
        self.reply(200, details.read(), [("X-Edit", "1")] if EDIT else [])

    def save(self):
        try:
            texts = json.loads(self.body())
        except RecursionError:
            raise ValueError("That request is nested too deeply.") from None
        if not isinstance(texts, dict):
            raise ValueError("A request must be a JSON object.")
        self.reply(*details.save(texts))

    def hand_on(self):
        """To the FX tools and back. They check the request themselves, so it has to reach them as it came."""
        body, headers = self.body(), {k: self.headers[k] for k in ("Content-Type", "If-Modified-Since") if k in self.headers}
        tools = HTTPConnection("127.0.0.1", FX_PORT)     # no time limit: a forecast can take minutes
        try:
            tools.request(self.command, self.path.removeprefix("/fx"), body, headers)
            got = tools.getresponse()
            data = got.read()
        except (OSError, HTTPException):
            return self.reply(502, {"error": "The FX tools do not answer."})
        finally:
            tools.close()
        self.send_response(got.status)
        for name in ("Content-Type", "Content-Length", "Cache-Control", "Last-Modified"):
            if name in got.headers:
                self.send_header(name, got.headers[name])
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/fx/"):
            return self.answer(self.hand_on)
        if self.path.partition("?")[0] == "/desktop/details.json":
            return self.answer(self.texts)
        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/fx/"):
            return self.answer(self.hand_on)
        if self.path != "/api/details" or not EDIT:
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":    # browsers ask first before another site may send this type
            return self.reply(415, {"error": "Requests must be JSON."})
        self.answer(self.save)


class Server(ThreadingHTTPServer):
    """Listens on this computer only."""
    request_queue_size = 100           # a page asks for all its files at once

    def __init__(self, port):
        super().__init__(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT}  (Ctrl+C to stop)", flush=True)
    try:
        Server(PORT).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
