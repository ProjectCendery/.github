"""Verify the small, explicitly public publication repository. No secret values in logs."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = frozenset({
    "profile/README.md", "README.md", "docs/PROJECT.md", "docs/RESOURCES.md",
    "PUBLICATION.md", ".gitignore", "scripts/check_public.py",
    ".github/workflows/public-profile.yml",
})
HOSTS = frozenset({"projectcendery.top", "preview.projectcendery.top", "welcome.projectcendery.top"})
URL = re.compile(r"https?://[^\s<>\"')]+", re.I)
SECRET = (
    re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    re.compile(r"\b(?:sk_live_|rk_live_)[A-Za-z0-9]{20,}\b"),
    re.compile(r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*['\"][A-Za-z0-9_./+!@#%=-]{16,}['\"]"),
)
def approved_url(value):
    try:
        u = urlsplit(value)
        if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password or u.port is not None:
            return False
    except ValueError:
        return False
    if u.query and not (u.path in ("/aurora", "/fr/aurora") and u.query == "demo"):
        return False
    return not re.search(r"/(?:api|actions|releases|downloads)/|\.(?:iso|exe|zip|pem|key|img|msi|dmg)$", u.path, re.I)

def verify():
    errors = []
    entries = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT).split(b"\0")
    paths = set()
    for entry in entries:
        if not entry:
            continue
        meta, raw = entry.split(b"\t", 1)
        mode, _, stage = meta.decode("ascii").split()
        path = raw.decode("utf-8", "surrogateescape")
        paths.add(path)
        if path not in ALLOWED:
            continue
        file = ROOT / path
        if mode not in ("100644", "100755") or stage != "0" or file.is_symlink() or not file.is_file():
            errors.append("Invalid file mode: " + path)
            continue
        if file.stat().st_size > 65536:
            errors.append("File too large: " + path)
            continue
        try:
            content = file.read_text(encoding="utf-8")
        except (UnicodeError, OSError):
            errors.append("Invalid UTF-8 file: " + path)
            continue
        if any(p.search(content) for p in SECRET):
            errors.append("Possible credential: " + path + " (value withheld)")
        if path.endswith(".md"):
            if any(not approved_url(u) for u in URL.findall(content)):
                errors.append("Unapproved URL: " + path)
            if re.search(r"<\s*(?:script|iframe|object|embed|form)\b", content, re.I):
                errors.append("Active HTML: " + path)
            if re.search(r"\b(?:src|href)\s*=\s*['\"](?:javascript:|data:|//)", content, re.I):
                errors.append("Unsafe link: " + path)
    if paths != ALLOWED:
        errors.append("Tracked files differ from the approved publication allowlist.")
    profile = (ROOT / "profile/README.md").read_text(encoding="utf-8")
    for marker in ("Project Cendery", "Français", "Public downloads remain closed", "cendery-new-574x631.webp"):
        if marker not in profile:
            errors.append("Required public profile text is missing.")
    if "--require-public" in sys.argv:
        try:
            event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
            if event["repository"]["private"] is not False or event["repository"]["full_name"] != "ProjectCendery/.github":
                errors.append("Unexpected repository identity or visibility.")
        except (OSError, KeyError, ValueError, TypeError):
            errors.append("Cannot verify repository identity.")
    return errors

if __name__ == "__main__":
    errors = verify()
    for error in errors:
        print("ERROR:", error, file=sys.stderr)
    if not errors:
        print("Public profile policy checks passed.")
    sys.exit(bool(errors))
