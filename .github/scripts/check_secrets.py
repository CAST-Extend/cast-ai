#!/usr/bin/env python3
"""Secrets and private-information check for pull requests.

This repository is public: everything pushed here is visible to anyone.
This script looks for credentials and private details in the lines a change
ADDS, so existing content is never re-flagged.

  BLOCK  high-confidence secrets (private keys, cloud/API tokens, JWTs, URLs
         with a password in them). These fail the check.
  WARN   things that are often private but can be legitimate (credential-like
         assignments with a real-looking value, non-CAST email addresses,
         private IP addresses, internal host names, personal folder paths).
         These are reported but never fail the check.

It cannot recognise customer or project names; those need a human look.

The report never prints the matched text: only the file, line number, rule
and the length of the match, so a leaked value is not copied into CI logs or
PR comments.

Usage:
    python3 .github/scripts/check_secrets.py --diff BASE HEAD     lines added between two commits (CI)
    python3 .github/scripts/check_secrets.py --staged             lines you are about to commit
    python3 .github/scripts/check_secrets.py --all                every file in the working tree
    python3 .github/scripts/check_secrets.py PATH [PATH ...]      specific files or folders
Add --markdown for PR-comment text. Exit status: 1 if any BLOCK finding, else 0.

To silence a single false positive, put "secret-scan: ignore" in a comment on
that line (or in the same line of text). Use it sparingly and only for values
that are clearly fake.

Standard library only; runs on Windows, macOS and Linux.
"""

import argparse
import math
import os
import re
import subprocess
import sys

BOT_MARKER = "<!-- secret-scan-bot -->"
IGNORE_MARK = "secret-scan: ignore"
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_LINE_CHARS = 5000
SKIP_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".webp", ".pdf", ".zip",
    ".gz", ".tgz", ".jar", ".class", ".woff", ".woff2", ".ttf", ".eot",
    ".mp4", ".mov", ".lock",
}

PLACEHOLDER_WORDS = (
    "your", "example", "placeholder", "changeme", "change-me", "xxx", "dummy",
    "sample", "redacted", "fake", "todo", "insert", "replace", "foo", "bar",
    "<", ">", "${", "{{", "%s", "%(", "****", "....", "...", "secret_here",
    "token_here", "password_here", "not-a-real", "notreal", "test",
    "env.", "environ", "getenv", "process.env",
)

# ---- BLOCK rules: well-known credential formats --------------------------
BLOCK_RULES = [
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[0-9A-Za-z]{16,}\b")),
    ("Atlassian API token", re.compile(r"\bATATT[0-9A-Za-z_\-=]{20,}")),
    ("Anthropic or OpenAI-style key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_\-]{32,}\b")),
    ("JSON Web Token", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    ("Azure storage or connection key", re.compile(r"\b(?:AccountKey|SharedAccessKey)=[A-Za-z0-9+/]{30,}={0,2}")),
    ("password inside a URL", re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s/:@'\"<>]{1,64}:([^\s/@'\"<>]{3,})@[^\s/'\"<>]+")),
    ("bearer token", re.compile(r"\b[Bb]earer\s+([A-Za-z0-9_\-\.=+/]{24,})")),
]

# ---- WARN rules ------------------------------------------------------------
ASSIGN = re.compile(
    r"""(?ix)
    \b[\w.\-]*(?:password|passwd|pwd|secret|api[_\-]?key|apikey|access[_\-]?key|
        auth[_\-]?token|private[_\-]?key|client[_\-]?secret|token)[\w.\-]*\s*
    [:=]\s*
    (?:"([^"\s]{8,})"|'([^'\s]{8,})'|([A-Za-z0-9/+_\-\.@!#%^&*]{20,}))
    """
)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@([A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,})\b")
ALLOWED_MAIL_DOMAINS = ("castsoftware.com", "example.com", "example.org", "example.net",
                        "noreply.github.com", "users.noreply.github.com", "anthropic.com",
                        "company.com", "yourcompany.com", "domain.com", "email.com")
PRIVATE_IP = re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")
INTERNAL_HOST = re.compile(r"\b[a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*\.(?:internal|corp|intranet|lan)\b", re.I)
USER_PATH = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/Users/|/home/)([A-Za-z0-9._\-]+)")
GENERIC_USERS = {"user", "username", "you", "your-user", "yourname", "name", "me", "runner",
                 "public", "default", "ubuntu", "admin", "root", "<user>", "shared", "example"}


def looks_placeholder(value):
    v = value.lower()
    if any(w in v for w in PLACEHOLDER_WORDS):
        return True
    if len(set(v)) <= 3:
        return True
    return False


def entropy(s):
    if not s:
        return 0.0
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    return -sum(c / len(s) * math.log2(c / len(s)) for c in counts.values())


def scan_line(text):
    """Return a list of (level, rule, length) for one line of text."""
    if IGNORE_MARK in text:
        return []
    text = text[:MAX_LINE_CHARS]
    out = []
    for name, rx in BLOCK_RULES:
        for m in rx.finditer(text):
            val = m.group(1) if m.groups() else m.group(0)
            if name in ("password inside a URL", "bearer token") and looks_placeholder(val):
                continue
            if name == "JSON Web Token" and looks_placeholder(m.group(0)):
                continue
            if name == "bearer token" and not re.search(r"\d", val):
                continue  # prose such as "Bearer tokenauthenticationheader"
            out.append(("BLOCK", name, len(val)))
    for m in ASSIGN.finditer(text):
        val = next(g for g in m.groups() if g)
        if looks_placeholder(val) or "(" in val or ")" in val:
            continue
        if re.fullmatch(r"[A-Za-z_][A-Za-z_.\-]*", val) and entropy(val) < 3.2:
            continue  # words and identifiers such as "oauth_client_secret" are not values
        if not (re.search(r"\d", val) and re.search(r"[A-Za-z]", val)):
            continue  # a real password or key mixes letters and digits
        out.append(("WARN", "credential-like value assigned in text", len(val)))
    for m in EMAIL.finditer(text):
        dom = m.group(1).lower()
        if not any(dom == d or dom.endswith("." + d) for d in ALLOWED_MAIL_DOMAINS):
            out.append(("WARN", "email address outside CAST", len(m.group(0))))
    for m in PRIVATE_IP.finditer(text):
        out.append(("WARN", "private IP address", len(m.group(0))))
    for m in INTERNAL_HOST.finditer(text):
        host = m.group(0).lower()
        if host in ("localhost.local",):
            continue
        out.append(("WARN", "internal-looking host name", len(host)))
    for m in USER_PATH.finditer(text):
        if m.group(1).lower() not in GENERIC_USERS and not looks_placeholder(m.group(1)):
            out.append(("WARN", "personal folder path (contains a user name)", len(m.group(1))))
    # one entry per (level, rule) per line is enough
    seen, dedup = set(), []
    for item in out:
        if item[:2] not in seen:
            seen.add(item[:2])
            dedup.append(item)
    return dedup


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def added_lines_from_diff(diff_text):
    """Yield (path, line_number, text) for every added line in a unified diff."""
    path, lineno = None, 0
    for raw in diff_text.splitlines():
        if raw.startswith("+++ "):
            p = raw[4:].strip()
            path = None if p == "/dev/null" else (p[2:] if p.startswith("b/") else p)
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            lineno = int(m.group(1)) if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            if path:
                yield path, lineno, raw[1:]
            lineno += 1


def skip_path(path):
    return os.path.splitext(path)[1].lower() in SKIP_EXT


def lines_from_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d != ".git"]
                for f in files:
                    yield from lines_from_files([os.path.join(root, f)])
            continue
        if not os.path.isfile(p) or skip_path(p) or os.path.getsize(p) > MAX_FILE_BYTES:
            continue
        try:
            with open(p, "r", encoding="utf-8") as fh:
                for i, line in enumerate(fh, 1):
                    yield p.replace("\\", "/"), i, line.rstrip("\n")
        except (UnicodeDecodeError, OSError):
            continue  # binary or unreadable


def collect(args):
    if args.diff:
        r = run(["git", "diff", "-U0", "--no-color", "--diff-filter=ACMR", args.diff[0], args.diff[1]])
        if r.returncode != 0:
            sys.stderr.write(r.stderr)
            sys.exit(2)
        return [t for t in added_lines_from_diff(r.stdout) if not skip_path(t[0])]
    if args.staged:
        r = run(["git", "diff", "--cached", "-U0", "--no-color", "--diff-filter=ACMR"])
        return [t for t in added_lines_from_diff(r.stdout) if not skip_path(t[0])]
    if args.all:
        r = run(["git", "ls-files"])
        return list(lines_from_files(r.stdout.splitlines()))
    return list(lines_from_files(args.paths))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check for secrets and private information.")
    ap.add_argument("paths", nargs="*", help="files or folders to scan")
    ap.add_argument("--diff", nargs=2, metavar=("BASE", "HEAD"), help="scan lines added between two commits")
    ap.add_argument("--staged", action="store_true", help="scan staged changes")
    ap.add_argument("--all", action="store_true", help="scan every tracked file")
    ap.add_argument("--markdown", action="store_true", help="print PR-comment text")
    args = ap.parse_args(argv)
    if not (args.diff or args.staged or args.all or args.paths):
        ap.error("give --diff, --staged, --all or at least one path")

    findings = []  # (level, path, line, rule, length)
    for path, lineno, text in collect(args):
        for level, rule, length in scan_line(text):
            findings.append((level, path, lineno, rule, length))
    findings.sort(key=lambda f: (f[0] != "BLOCK", f[1], f[2]))
    blocks = [f for f in findings if f[0] == "BLOCK"]
    warns = [f for f in findings if f[0] == "WARN"]

    if args.markdown:
        print(BOT_MARKER)
        print("<!-- findings: %d block, %d warn -->" % (len(blocks), len(warns)))
        if not findings:
            print("**Secret and private-info scan:** nothing found in the lines this PR adds.")
            return 0
        print("**Secret and private-info scan** (this repository is public: anything merged is visible to everyone)\n")
        if blocks:
            print("**Possible secrets - please remove these and, if they were real, rotate/revoke them.** "
                  "Removing them from a later commit is not enough: they stay in the PR history.\n")
            for _, p, n, rule, ln in blocks:
                print("- `%s:%d` - %s (%d characters)" % (p, n, rule, ln))
            print()
        if warns:
            print("Worth a look (may be fine):\n")
            for _, p, n, rule, ln in warns[:50]:
                print("- `%s:%d` - %s" % (p, n, rule))
            if len(warns) > 50:
                print("- ... and %d more" % (len(warns) - 50))
            print()
        print("Matched text is deliberately not shown. Customer and project names cannot be detected "
              "automatically - please check for those yourself. See `.github/CONTRIBUTING.md`.")
    else:
        for level, p, n, rule, ln in findings:
            print("%-5s %s:%d  %s (%d chars)" % (level, p, n, rule, ln))
        print("\n%d possible secret(s), %d item(s) worth a look." % (len(blocks), len(warns)))
    return 1 if blocks else 0


if __name__ == "__main__":
    sys.exit(main())
