"""Nothing private or secret may reach Git. Reads every file that is tracked or about to be."""
import re, subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "access token": r"\b(sk-[\w-]{16,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|hf_[A-Za-z0-9]{20,}"
                    r"|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,})",
    "password or key written into the code": r"(?i)\b\w*(api_?key|secret|passwo?r?d|access_?token|auth_?token)\w*[\"']?"
                                            r"\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']",
    "home folder path": r"(/Users/|/home/|\\Users\\)[A-Za-z]\w*",
    "email address": r"[\w.+-]+@[\w-]+\.[a-z]{2,}",
}
# The contact address belongs here: German law requires it in the imprint, and the desktop shows it under Contact and in the CV.
CONTACT_PAGES = {"index.html", "legal.html", "desktop/apps.js", "docs/cv.html"}
PRIVATE_FILES = r"(^|/)(data|runs|cache|weights|\.venv)/|\.(csv|db|sqlite\d?|npz|safetensors|env|pem|key)$|(^|/)\.env"


def tracked():
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard"]
    listing = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if listing.returncode:
        pytest.skip("not a Git checkout")
    return [name for name in listing.stdout.splitlines() if (ROOT / name).is_file()]


def findings(name, text):
    for kind, pattern in SECRETS.items():
        if kind == "email address" and name in CONTACT_PAGES:
            continue
        for match in re.finditer(pattern, text):
            yield f"{name}:{text.count(chr(10), 0, match.start()) + 1}: {kind}"


def test_no_private_files():
    assert [name for name in tracked() if re.search(PRIVATE_FILES, name)] == []


def test_no_secrets_or_personal_details():
    found = []
    for name in tracked():
        if name.startswith("vendor/") or name == "tests/test_privacy.py":
            continue
        data = (ROOT / name).read_bytes()
        if b"\0" not in data:
            found += findings(name, data.decode("utf8", "ignore"))
    assert found == []


@pytest.mark.parametrize("line", [
    "OANDA_API_KEY = '0123456789abcdef'",
    'headers = {"access_token": "abcdef1234567890"}',
    "token = ghp_" + "a" * 36,
    "path = /Users/someone/Desktop",
    "contact: someone@example.com",
    "-----BEGIN RSA PRIVATE KEY-----",
])
def test_the_scan_notices(line):
    assert list(findings("module.py", line))
