"""A headless Chrome for the tests, the CV and the wallpaper: an empty profile of its own, no outside network, and
nothing to install, because it is driven over a pipe with the DevTools protocol."""
import base64, fcntl, json, os, select, shutil, subprocess, tempfile, time

MAC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME = MAC if os.path.exists(MAC) else shutil.which("google-chrome") or shutil.which("chromium")
FLAGS = ["--headless=new", "--remote-debugging-pipe", "--no-first-run", "--disable-background-networking", "--disable-sync",
         "--disable-component-update", "--disable-default-apps", "--disable-extensions", "--use-mock-keychain",
         "--password-store=basic", "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"]


def pipe():
    """Both ends get high numbers, so that handing them to Chrome as 3 and 4 overwrites nothing."""
    ends = os.pipe()
    high = [fcntl.fcntl(fd, fcntl.F_DUPFD, 10) for fd in ends]
    for fd in ends:
        os.close(fd)
    return high


def reason(details):
    return details.get("exception", {}).get("description") or details["text"]


class Chrome:
    def __init__(self):
        (hears, self.out), (self.inp, says) = pipe(), pipe()
        self.profile = tempfile.mkdtemp(prefix="chrome_")
        start = ["/bin/sh", "-c", f'exec "$0" "$@" 3<&{hears} 4>&{says}', CHROME, *FLAGS]
        self.process = subprocess.Popen([*start, f"--user-data-dir={self.profile}", "about:blank"], pass_fds=(hears, says),
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(hears); os.close(says)
        self.buffer, self.count, self.events, self.session = b"", 0, [], None
        target = self.ask("Target.createTarget", url="about:blank")["targetId"]
        self.session = self.ask("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
        for part in ("Page", "Runtime", "DOM", "Log"):
            self.ask(part + ".enable")

    def close(self):
        self.session = None
        try:
            self.ask("Browser.close")
            self.process.wait(10)
        finally:
            self.process.kill()
            os.close(self.out); os.close(self.inp)
            shutil.rmtree(self.profile, ignore_errors=True)

    def ask(self, method, seconds=30, **params):
        """One command of the DevTools protocol and its reply. What the page reports meanwhile is kept in `events`."""
        self.count += 1
        message = {"id": self.count, "method": method, "params": params, **({"sessionId": self.session} if self.session else {})}
        os.write(self.out, json.dumps(message).encode() + b"\0")
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            while b"\0" in self.buffer:
                raw, self.buffer = self.buffer.split(b"\0", 1)
                reply = json.loads(raw)
                if reply.get("id") == self.count:
                    if "error" in reply:
                        raise RuntimeError(f"{method}: {reply['error']['message']}")
                    return reply["result"]
                self.events.append(reply)
            if select.select([self.inp], [], [], .2)[0]:
                self.buffer += os.read(self.inp, 1 << 20)
        raise TimeoutError(method)

    def js(self, code, seconds=30):
        """The value of an expression in the page; promises are waited for."""
        reply = self.ask("Runtime.evaluate", seconds, expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in reply:
            raise RuntimeError(reason(reply["exceptionDetails"]))
        return reply["result"].get("value")

    def until(self, code, seconds=20):
        end = time.monotonic() + seconds
        while not self.js(f"!!({code})"):
            if time.monotonic() > end:
                raise TimeoutError(f"{code}\n{self.errors()}\n{self.js('document.body.innerText.slice(0, 1500)')}")
            time.sleep(.03)

    def click(self, selector):
        self.js(f"document.querySelector({json.dumps(selector)}).click()")

    def open(self, url):
        self.ask("Page.navigate", url=url)
        self.until(f"location.href.startsWith({json.dumps(url.split('#')[0])}) && document.readyState === 'complete'")

    def before(self, script):
        """Runs in every page before its own scripts."""
        self.ask("Page.addScriptToEvaluateOnNewDocument", source=script)

    def resize(self, width, height, phone=False):
        self.ask("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=phone)
        self.ask("Emulation.setTouchEmulationEnabled", enabled=phone, maxTouchPoints=5 if phone else 1)

    def calm(self, on=True):
        self.ask("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce" if on else ""}])

    def upload(self, selector, path):
        page = self.ask("DOM.getDocument")["root"]["nodeId"]
        field = self.ask("DOM.querySelector", nodeId=page, selector=selector)["nodeId"]
        self.ask("DOM.setFileInputFiles", nodeId=field, files=[str(path)])

    def picture(self, path, full=False):
        with open(path, "wb") as f:
            f.write(base64.b64decode(self.ask("Page.captureScreenshot", format="png", captureBeyondViewport=full)["data"]))

    def pdf(self):
        """What the print button gives, as the bytes of a PDF."""
        return base64.b64decode(self.ask("Page.printToPDF", printBackground=True, preferCSSPageSize=True)["data"])

    def errors(self):
        """Script errors and failed requests since the last call."""
        self.ask("Runtime.evaluate", expression="1")
        events, self.events = self.events, []
        thrown = [e["params"]["exceptionDetails"] for e in events if e.get("method") == "Runtime.exceptionThrown"]
        logged = [e["params"]["entry"] for e in events if e.get("method") == "Log.entryAdded"]
        return [reason(x) for x in thrown] + [f"{x['text']} {x.get('url', '')}" for x in logged if x["level"] == "error"]
