#!/usr/bin/env python3
"""Leak scan: run before this folder is shown to anyone.

    python3 scripts/leak_scan.py [--denylist FILE]

1. Secret patterns (tokens, keys, private keys).
2. Email addresses other than example.com and example.org.
3. Phone-number shapes.
4. Home-folder paths (/Users/<name>, /home/<name>).
5. The em dash and en dash.
6. A private denylist, one regular expression per line, kept OUTSIDE this folder (default
   ~/.config/scripture-for-systems/denylist.txt, or SFS_DENYLIST). Put names of people, your employer, your
   church and your machines there. Hits listed in scripts/leak_allow.txt as <file>:<regex> are allowed
   (the author line in LICENSE, the links to the author's public repositories).
Exit 0 clean, 1 findings. Adapted from scripts/leak_scan.py in https://github.com/VadneyK/steward-hub (MIT).
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS = {
    "github token": r"\bgh[pousr]_[A-Za-z0-9]{30,}",
    "api key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "aws key": r"\bAKIA[0-9A-Z]{16}\b",
    "google key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
OK_DOMAINS = {"example.com", "example.org"}
PHONE = re.compile(r"(?<![\w.])(\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\w.])")
HOME = re.compile(r"/(Users|home)/[a-z][\w.-]+")
DASHES = [chr(0x2014), chr(0x2013)]


def files():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True,
                         text=True).stdout.split("\n")
    return [ROOT / f for f in out if f and (ROOT / f).is_file()]


def main(argv):
    deny_path = Path(os.environ.get("SFS_DENYLIST") or Path.home() / ".config/scripture-for-systems/denylist.txt")
    if "--denylist" in argv:
        deny_path = Path(argv[argv.index("--denylist") + 1])
    deny = []
    if deny_path.exists():
        deny = [l.strip() for l in deny_path.read_text().splitlines() if l.strip() and not l.startswith("#")]
    allow = []
    allow_file = ROOT / "scripts/leak_allow.txt"
    if allow_file.exists():
        for l in allow_file.read_text().splitlines():
            if l.strip() and not l.startswith("#") and ":" in l:
                f, rx = l.split(":", 1)
                allow.append((f.strip(), rx.strip()))

    findings = []
    for p in files():
        rel = str(p.relative_to(ROOT))
        if rel == "scripts/leak_allow.txt":
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for name, rx in SECRETS.items():
                if re.search(rx, line):
                    findings.append("%s:%d: %s" % (rel, n, name))
            for m in EMAIL.finditer(line):
                if m.group(1).lower() not in OK_DOMAINS:
                    findings.append("%s:%d: email %s" % (rel, n, m.group(0)))
            if PHONE.search(line):
                findings.append("%s:%d: phone-like number" % (rel, n))
            if HOME.search(line):
                findings.append("%s:%d: home-folder path" % (rel, n))
            for c in DASHES:
                if c in line:
                    findings.append("%s:%d: dash U+%04X" % (rel, n, ord(c)))
            for rx in deny:
                for m in re.finditer(rx, line, re.I):
                    if not any(f == rel and re.search(a, line, re.I) for f, a in allow):
                        findings.append("%s:%d: denylist /%s/ matched \"%s\"" % (rel, n, rx, m.group(0)))
    print("leak scan: %d files, %d denylist terms (%s), %d findings" % (
        len(files()), len(deny), deny_path if deny else "no denylist found", len(findings)))
    for f in findings:
        print("  " + f)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
