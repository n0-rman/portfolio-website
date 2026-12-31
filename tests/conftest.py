"""The real server of the site, with a stand-in for the FX tools, which are a program of their own."""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import server

PAGE = b"<!doctype html><link rel=icon href='data:,'><a href='./'>Decline</a>"


class Tools(BaseHTTPRequestHandler):
    """A page with the one link the desktop listens to; every other address repeats what it was asked."""

    def do_GET(self):
        page = self.path == "/forecast.html"
        size = int(self.headers.get("Content-Length") or 0)
        told = "|".join([self.command, self.path, self.headers.get("Content-Type", ""), self.rfile.read(size).decode()])
        data = PAGE if page else f'{{"told": "{told}"}}'.encode()
        self.send_response(409 if self.path == "/api/busy" else 200)
        self.send_header("Content-Type", "text/html" if page else "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "max-age=5" if page else "no-cache")
        self.end_headers()
        self.wfile.write(data)

    do_POST = do_GET

    def log_message(self, *args):
        pass


def serve(httpd):
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


@pytest.fixture(scope="session")
def port():
    tools, site = serve(ThreadingHTTPServer(("127.0.0.1", 0), Tools)), serve(server.Server(0))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(server, "FX_PORT", tools.server_port)
        patch.setattr(server, "EDIT", True)
        patch.setattr(server.Handler, "log_message", lambda *args: None)
        yield site.server_port
    for httpd in (site, tools):
        httpd.shutdown()
        httpd.server_close()


@pytest.fixture(scope="session")
def site(port):
    return f"http://127.0.0.1:{port}/"
