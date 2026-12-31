"""The local server answers this computer only, serves nothing but the site and hands /fx/ on."""
import http.client, json, socket, threading

import pytest

import server
from tools import details


def ask(port, method, path, host=None, body=None, kind="application/json"):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.putrequest(method, path, skip_host=True)
    connection.putheader("Host", host or f"localhost:{port}")
    if body is not None:
        connection.putheader("Content-Type", kind)
        connection.putheader("Content-Length", str(len(body)))
    connection.endheaders(body)
    response = connection.getresponse()
    return response.status, response.read()


@pytest.mark.parametrize("path", [
    "/.git/config", "/.git/HEAD", "/.gitignore", "/server.py", "/tools/details.py", "/docs/cv.html", "/tools/browser.py", "/fx",
    "/desktop/", "/desktop/../server.py", "/desktop/..%2f.git/config", "/desktop/%2e%2e/server.py", "/.env",
    "/desktop/%00", "/desktop/main.js%00", "/%00", f"/desktop/{'a' * 5000}",
])
def test_private_paths_are_not_served(port, path):
    assert ask(port, "GET", path)[0] == 404


@pytest.mark.parametrize("path", ["/", "/index.html", "/desktop/main.js", "/me.webp"])
def test_the_site_is_served(port, path):
    assert ask(port, "GET", path)[0] == 200


@pytest.mark.parametrize("host", ["evil.example", "evil.example:8001", "localhost.evil.example", ""])
def test_other_host_names_are_refused(port, host):
    """DNS rebinding: a hostile site can point its own name at this computer, but it cannot change the Host header."""
    assert ask(port, "GET", "/", host=host or " ")[0] == 403
    assert ask(port, "GET", "/fx/api/setup", host=host or " ")[0] == 403
    assert ask(port, "POST", "/api/details", host=host or " ", body=b"{}")[0] == 403


def test_what_goes_to_the_fx_tools(port):
    def tell(*given, **more):
        status, reply = ask(port, *given, **more)
        return status, json.loads(reply)["told"]

    assert tell("GET", "/fx/api/bars?step=1800&x=%20") == (200, "GET|/api/bars?step=1800&x=%20||")
    assert tell("POST", "/fx/api/check", body=b"[1]") == (200, "POST|/api/check|application/json|[1]")
    # the type arrives as it was sent, because the tools are the ones that refuse what another site can send
    assert tell("POST", "/fx/api/check", body=b"1", kind="text/plain") == (200, "POST|/api/check|text/plain|1")
    assert tell("POST", "/fx/api/busy", body=b"") == (409, "POST|/api/busy|application/json|")


def test_the_fx_tools_say_what_may_be_kept(port):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request("GET", "/fx/forecast.html")
    assert connection.getresponse().headers.get_all("Cache-Control") == ["max-age=5"]


def test_without_the_fx_tools(port, monkeypatch):
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))                      # taken, but nobody listens
        monkeypatch.setattr(server, "FX_PORT", free.getsockname()[1])
        assert ask(port, "GET", "/fx/api/setup") == (502, b'{"error": "The FX tools do not answer."}')
        assert ask(port, "GET", "/")[0] == 200


@pytest.mark.parametrize("path", ["/api/details", "/fx/api/check"])
def test_a_request_of_an_impossible_length_is_refused(port, path):
    """With -1 the server would wait for more until the caller hangs up."""
    with socket.create_connection(("127.0.0.1", port), timeout=10) as caller:
        caller.sendall(f"POST {path} HTTP/1.0\r\nHost: localhost\r\nContent-Type: application/json\r\n"
                       "Content-Length: -1\r\n\r\n{}".encode())
        assert caller.recv(12) == b"HTTP/1.0 400"


def test_details_must_be_json(port):
    for kind in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data"):
        assert ask(port, "POST", "/api/details", body=b'{"name": "x"}', kind=kind)[0] == 415
    for body in (b"[1]", b'"x"', b"1", b"null", b"{", b'{"a":' * 100_000):
        assert ask(port, "POST", "/api/details", body=body)[0] == 400
    assert ask(port, "POST", "/index.html", body=b"{}")[0] == 404


def test_details_change_only_when_that_is_switched_on(port, monkeypatch, tmp_path):
    monkeypatch.setattr(details, "FILE", tmp_path / "details.json")
    monkeypatch.setattr(server, "EDIT", False)
    assert ask(port, "POST", "/api/details", body=b'{"name": "x"}')[0] == 404 and not details.FILE.exists()


def test_a_mistake_in_the_details_is_not_an_empty_file(port, monkeypatch, tmp_path):
    monkeypatch.setattr(details, "FILE", tmp_path / "details.json")
    details.FILE.write_text('{"name": "x",}')
    status, reply = ask(port, "GET", "/desktop/details.json")
    assert status == 500 and b"has a mistake" in reply


def test_details_are_saved_even_if_the_cv_cannot_be_printed(port, monkeypatch, tmp_path):
    def fail(_):
        raise RuntimeError("Chrome did not start")

    monkeypatch.setattr(details, "FILE", tmp_path / "details.json")
    monkeypatch.setattr(details, "print_cv", fail)
    status, reply = ask(port, "POST", "/api/details", body=b'{"name": "x"}')
    assert (status, json.loads(reply)) == (200, {"details": {"name": "x"}, "cv": False})
    assert json.loads(details.FILE.read_text()) == {"name": "x"}


def test_a_crowd_of_requests_is_answered():
    """A page asks for all its files at once."""
    httpd = server.Server(0)
    crowd = [socket.create_connection(("127.0.0.1", httpd.server_port), timeout=10) for _ in range(60)]
    for one in crowd:
        one.sendall(b"GET /index.html HTTP/1.0\r\nHost: localhost\r\n\r\n")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    assert [one.recv(12) for one in crowd] == [b"HTTP/1.0 200"] * 60
    for one in crowd:
        one.close()
    httpd.shutdown()
    httpd.server_close()
