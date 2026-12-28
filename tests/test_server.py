"""The local server answers this computer only, serves nothing but the site and hands /api/ on."""
import http.client, json, socket, threading

import pytest

import server


@pytest.fixture(scope="module")
def port():
    httpd = server.Server(0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd.server_port
    httpd.shutdown()
    httpd.server_close()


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
    "/.git/config", "/.git/HEAD", "/data/", "/data/EURUSD_M30.csv", "/server.py", "/terminal/data.py", "/weights/",
    "/runs/terminal.db", "/cache/x",
    "/fonts/", "/fonts/../data/EURUSD_M30.csv", "/fonts/..%2f.git/config", "/vendor/%2e%2e/server.py", "/.env", "/Kronos/LICENSE",
    "/js/%00", "/js/common.js%00", "/%00", f"/js/{'a' * 5000}",
])
def test_private_paths_are_not_served(port, path):
    assert ask(port, "GET", path)[0] == 404


@pytest.mark.parametrize("path", ["/", "/index.html", "/forecast.html", "/legal.html", "/vendor/LICENSE"])
def test_the_site_is_served(port, path):
    assert ask(port, "GET", path)[0] == 200


@pytest.mark.parametrize("host", ["evil.example", "evil.example:8000", "localhost.evil.example", ""])
def test_other_host_names_are_refused(port, host):
    """DNS rebinding: a hostile site can point its own name at this computer, but it cannot change the Host header."""
    assert ask(port, "GET", "/", host=host or " ")[0] == 403
    assert ask(port, "POST", "/api/forecast", host=host or " ", body=b"{}")[0] == 403


@pytest.mark.parametrize("kind", ["text/plain", "application/x-www-form-urlencoded", "multipart/form-data"])
def test_types_another_site_can_send_are_refused(port, kind):
    status, reply = ask(port, "POST", "/api/forecast", body=b'{"candles": []}', kind=kind)
    assert status == 415 and b"JSON" in reply


class Told:
    """In the place of terminal/api.py: repeats what it was asked."""

    def handle(self, *asked):
        if asked[1] == "/api/broken":
            raise KeyError("x")
        return 409 if asked[1] == "/api/busy" else 200, asked


@pytest.fixture
def told(monkeypatch):
    monkeypatch.setattr(server, "api", Told())


def test_what_goes_to_the_api(port, told, capsys):
    def tell(*given, **more):
        status, reply = ask(port, *given, **more)
        return status, json.loads(reply)

    assert tell("GET", "/api/datasets/1f/bars?step=1800&x=%20") == (
        200, ["GET", "/api/datasets/1f/bars", {"step": "1800", "x": " "}])
    assert tell("POST", "/api/check?x", body=b'{"a": [1]}') == (200, ["POST", "/api/check", {"a": [1]}])
    assert tell("POST", "/api/busy", body=b"{}") == (409, ["POST", "/api/busy", {}])
    for body in (b"[1]", b'"x"', b"1", b"null"):
        assert tell("POST", "/api/check", body=body) == (400, {"error": "A request must be a JSON object."})
    assert tell("POST", "/api/check", body=b"{")[0] == tell("POST", "/api/check", body=b'{"a":' * 100_000)[0] == 400
    assert tell("POST", "/api/check", body=b"{}", kind="text/plain")[0] == 415
    assert tell("GET", "/api/broken") == (500, {"error": "KeyError: 'x'"}) and "Traceback" in capsys.readouterr().err


def test_a_request_of_an_impossible_length_is_refused(port, told):
    """With -1 the server would wait for more until the caller hangs up."""
    with socket.create_connection(("127.0.0.1", port), timeout=10) as caller:
        caller.sendall(b"POST /api/check HTTP/1.0\r\nHost: localhost\r\nContent-Type: application/json\r\n"
                       b"Content-Length: -1\r\n\r\n{}")
        assert caller.recv(12) == b"HTTP/1.0 400"


def test_a_reply_never_holds_what_json_does_not_know(port, told):
    """JavaScript cannot read NaN, so the whole reply would be lost."""
    status, reply = ask(port, "POST", "/api/check", body=b'{"a": NaN}')
    assert status == 400 and b"NaN" not in reply


@pytest.mark.parametrize("method, path", [("HEAD", "/api/setup"), ("GET", "/api"), ("GET", "/apis"), ("POST", "/legal.html")])
def test_other_addresses_do_not_reach_the_api(port, told, method, path):
    assert ask(port, method, path, body=b"{}" if method == "POST" else None)[0] == 404


def test_a_crowd_of_requests_is_answered():
    """A page asks for all its files at once, and a run may keep Python busy at that moment."""
    httpd = server.Server(0)
    crowd = [socket.create_connection(("127.0.0.1", httpd.server_port), timeout=10) for _ in range(60)]
    for one in crowd:
        one.sendall(b"GET /legal.html HTTP/1.0\r\nHost: localhost\r\n\r\n")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    assert [one.recv(12) for one in crowd] == [b"HTTP/1.0 200"] * 60
    for one in crowd:
        one.close()
    httpd.shutdown()
    httpd.server_close()
