"""Saves what the owner writes into the window "My details" to desktop/details.json, and prints it into the CV."""
import json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE, CV, SOURCE = ROOT / "desktop" / "details.json", ROOT / "desktop" / "CV_Altanbagana.pdf", ROOT / "docs" / "cv.html"
MOST_FIELDS, MOST_LETTERS = 40, 3000


def read():
    return json.loads(FILE.read_bytes()) if FILE.exists() else {}


def replace(path, data):
    """All of it or nothing, so that a page never reads half a file."""
    fresh = path.with_name(path.name + ".new")
    fresh.write_bytes(data)
    os.replace(fresh, path)


def print_cv(details):
    """Says whether it worked: it needs Google Chrome."""
    from tests.browser import CHROME, Chrome                # only here, so that the server also starts without it
    if not CHROME:
        return False
    chrome = Chrome()
    try:
        chrome.open(SOURCE.as_uri())
        chrome.js(f"fill({json.dumps(details)})")
        replace(CV, chrome.pdf())
        return True
    finally:
        chrome.close()


def save(body):
    fine = all(k.isidentifier() and isinstance(v, str) and len(v) <= MOST_LETTERS for k, v in body.items())
    if len(body) > MOST_FIELDS or not fine:
        raise ValueError(f"Details are at most {MOST_FIELDS} texts of up to {MOST_LETTERS} letters.")
    details = {k: v.strip() for k, v in body.items() if v.strip()}
    replace(FILE, json.dumps(details, ensure_ascii=False, indent=2).encode())
    return 200, {"details": details, "cv": print_cv(details)}
