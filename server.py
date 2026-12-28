#!/usr/bin/env python3
"""Local server for the portfolio and the FX tools: serves the pages, answers POST /api/forecast with Kronos, and hands
everything else under /api/ to terminal/api.py.

    .venv/bin/python server.py            then open http://localhost:8000

The forecast range comes from simulating many possible futures (see fast_kronos.py):
low = 10th percentile, mid = median, high = 90th percentile of the simulated closing prices.

Optional settings (environment variables):
    FX_MODEL=NeoQuasar/Kronos-base               model id or weights folder (default: weights/, else download)
    FX_TOKENIZER=NeoQuasar/Kronos-Tokenizer-base
    FX_MAX_CONTEXT=512                           512 for base and small, 2048 for mini
    FX_SAMPLES=20                                simulated futures per forecast (more = smoother range, slower)
    FX_DEVICE=mps                                mps / cuda:0 / cpu (default: automatic)
    PORT=8000
"""
import json, os, threading, traceback
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl

import numpy as np
import pandas as pd

from fast_kronos import load_kronos, predict_paths
from terminal.api import Api
from terminal.data import future_times
from tools import details

ROOT = Path(__file__).resolve().parent
MODEL_ID = os.environ.get("FX_MODEL", "NeoQuasar/Kronos-base")
TOKENIZER_ID = os.environ.get("FX_TOKENIZER", "NeoQuasar/Kronos-Tokenizer-base")
MAX_CONTEXT = int(os.environ.get("FX_MAX_CONTEXT", 512))
SAMPLES = int(os.environ.get("FX_SAMPLES", 20))
DEVICE = os.environ.get("FX_DEVICE") or None
PORT = int(os.environ.get("PORT", 8000))
LOOKBACK = min(100, MAX_CONTEXT)       # bars of history the model reads; more pulls every forecast towards the average price
MIN_BARS, MAX_STEPS, MAX_BODY = 64, 480, 40_000_000
LOW_Q, HIGH_Q = 10, 90
HOSTS = {"localhost", "127.0.0.1"}
PUBLIC = {"index.html", "desktop.html", "desktop", "forecast.html", "legal.html", "terminal.css", "js", "me.webp", "fonts",
          "vendor"}

kronos = api = None                    # (model, tokenizer) and the rest of /api/, both made in main()
LOCK = threading.Lock()                # one forecast at a time


def prepare(candles, step_s):
    """Clean the candles, resample finer data up to the forecast interval, drop a bar that is still forming."""
    cols = ["time", "open", "high", "low", "close", "volume"]
    try:
        df = pd.DataFrame(candles)[cols].astype(float)
    except (KeyError, ValueError, TypeError):
        raise ValueError("Each candle needs time, open, high, low, close and volume.") from None
    df = df.replace([np.inf, -np.inf], np.nan).dropna().sort_values("time").drop_duplicates("time")
    df["time"] = df["time"].astype("int64")
    if len(df) < 3:
        raise ValueError("Not enough candles.")
    native = int(np.median(np.diff(df["time"].to_numpy())))
    last_native = int(df["time"].iloc[-1])
    if native > step_s * 1.01:
        raise ValueError(f"Your data has {native // 60}-minute bars; the forecast needs {step_s // 60}-minute or finer data.")
    if native < step_s * 0.99:
        df = (df.groupby(df["time"] // step_s * step_s)
                .agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                     close=("close", "last"), volume=("volume", "sum"))
                .reset_index())
        if last_native < df["time"].iloc[-1] + step_s - native:
            df = df.iloc[:-1]
    return df.reset_index(drop=True)


def forecast(body):
    try:
        step_s, steps = int(body.get("interval_minutes", 30)) * 60, int(body.get("steps", 48))
    except (TypeError, ValueError, OverflowError):
        raise ValueError("interval_minutes and steps must be whole numbers.") from None
    if step_s < 60:
        raise ValueError("interval_minutes must be at least 1.")
    if not 1 <= steps <= MAX_STEPS:
        raise ValueError(f"steps must be between 1 and {MAX_STEPS}.")
    df = prepare(body.get("candles") or [], step_s)
    if len(df) < MIN_BARS:
        raise ValueError(f"Need at least {MIN_BARS} bars of {step_s // 60} minutes; got {len(df)}.")
    future = future_times(df["time"].tolist(), steps, step_s)
    hist = df.iloc[-LOOKBACK:]
    x_ts = pd.Series(pd.to_datetime(hist["time"].to_numpy(), unit="s"))
    y_ts = pd.Series(pd.to_datetime(future, unit="s"))
    with LOCK:
        paths = predict_paths(*kronos, hist, x_ts, y_ts, samples=SAMPLES, max_context=MAX_CONTEXT)
    close = paths[:, :, 3]                 # (samples, steps); columns are open, high, low, close, volume, amount
    low, mid, high = np.percentile(close, [LOW_Q, 50, HIGH_Q], axis=0)
    r = lambda a: np.round(a, 6).tolist()
    return {"times": future, "low": r(low), "mid": r(mid), "high": r(high), "samples": SAMPLES, "paths": r(close)}


class Handler(SimpleHTTPRequestHandler):
    """Only answers this computer, and only shows the site itself: a web page open in another tab must not be able to
    start work here or read price data, results or the Git history."""

    def parse_request(self):                            # runs before every method
        if not super().parse_request():
            return False
        if self.headers.get("Host", "").rsplit(":", 1)[0] in HOSTS:
            return True
        self.send_error(403, f"Open this tool at http://localhost:{PORT}")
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
        # Fonts and the chart library never change; everything else is re-checked (a quick 304 when unchanged).
        fixed = self.command == "GET" and self.path.startswith(("/fonts/", "/vendor/"))
        self.send_header("Cache-Control", "max-age=31536000, immutable" if fixed else "no-cache")
        super().end_headers()

    def reply(self, code, obj):
        data = json.dumps(obj, allow_nan=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def answer(self, work):
        """Sends the (status, reply) of `work`, or what went wrong in it."""
        try:
            self.reply(*work())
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
            raise ValueError("That request is too large. Try a shorter history.")
        try:
            body = json.loads(self.rfile.read(size))
        except RecursionError:
            raise ValueError("That request is nested too deeply.") from None
        if not isinstance(body, dict):
            raise ValueError("A request must be a JSON object.")
        return body

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/desktop/details.json":
            return self.reply(200, details.read())
        if not path.startswith("/api/"):
            return super().do_GET()
        self.answer(lambda: api.handle("GET", path, dict(parse_qsl(query))))

    def do_POST(self):
        path = self.path.partition("?")[0]
        if not path.startswith("/api/"):
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":    # browsers ask first before another site may send this type
            return self.reply(415, {"error": "Requests must be JSON."})
        if path == "/api/forecast":
            return self.answer(lambda: (200, forecast(self.body())))
        if path == "/api/details":
            return self.answer(lambda: details.save(self.body()))
        self.answer(lambda: api.handle("POST", path, self.body()))


class Server(ThreadingHTTPServer):
    """Listens on this computer only."""
    request_queue_size = 100           # a page asks for all its files at once, also while a run keeps Python busy

    def __init__(self, port):
        super().__init__(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))


def main():
    global kronos, api
    print(f"Loading {MODEL_ID} ...", flush=True)
    kronos = load_kronos(MODEL_ID, TOKENIZER_ID, DEVICE)
    api = Api(kronos, LOCK)
    print(f"Model ready on {next(kronos[0].parameters()).device}.\nOpen http://localhost:{PORT}  (Ctrl+C to stop)", flush=True)
    try:
        Server(PORT).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
