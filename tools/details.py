"""Saves what the owner writes into the window "My details" to desktop/details.json, and prints it into the CV.
Photos for My Ger go to desktop/photos/."""
import base64, binascii, hashlib, json, os, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE, CV, SOURCE = ROOT / "desktop" / "details.json", ROOT / "desktop" / "CV_Altanbagana.pdf", ROOT / "docs" / "cv.html"
PHOTOS = ROOT / "desktop" / "photos"
MOST_FIELDS, MOST_LETTERS, MOST_BYTES = 40, 3000, 4_000_000


def read():
    try:
        return json.loads(FILE.read_bytes()) if FILE.exists() else {}
    except ValueError as e:                                 # not taken for an empty file, which the next save would make of it
        raise RuntimeError(f"desktop/details.json has a mistake in it: {e}") from e


def replace(path, data):
    """All of it or nothing, so that a page never reads half a file."""
    fresh = path.with_name(path.name + ".new")
    fresh.write_bytes(data)
    os.replace(fresh, path)


def print_cv(details):
    """Says whether it worked: it needs Google Chrome."""
    from tools.browser import CHROME, Chrome                # only here, so that the server also starts without it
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


def keep_photo(text):
    """A photo is named after what is in it, so the same one is never kept twice."""
    try:
        photo = base64.b64decode(text, validate=True)
    except (binascii.Error, TypeError, ValueError):
        photo = b""
    if not photo.startswith(b"\xff\xd8\xff") or len(photo) > MOST_BYTES:
        raise ValueError(f"A photo must be a JPEG of at most {MOST_BYTES // 1_000_000} MB.")
    name = hashlib.sha256(photo).hexdigest()[:12] + ".jpg"
    PHOTOS.mkdir(exist_ok=True)
    replace(PHOTOS / name, photo)
    return name


def save(body):
    if set(body) == {"photo"}:
        return 200, {"photo": keep_photo(body["photo"])}
    fine = all(k.isidentifier() and isinstance(v, str) and len(v) <= MOST_LETTERS for k, v in body.items())
    if len(body) > MOST_FIELDS or not fine:
        raise ValueError(f"Details are at most {MOST_FIELDS} texts of up to {MOST_LETTERS} letters.")
    details = {k: v.strip() for k, v in body.items() if v.strip()}
    replace(FILE, json.dumps(details, ensure_ascii=False, indent=2).encode())
    try:
        printed = print_cv(details)
    except Exception:                                       # the texts are saved all the same
        traceback.print_exc()
        printed = False
    return 200, {"details": details, "cv": printed}
