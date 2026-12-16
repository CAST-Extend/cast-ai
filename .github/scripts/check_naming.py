#!/usr/bin/env python3
"""Naming-collision advisory for community/ skills.

Informational only: this script never fails a build and never blocks a PR.
It looks for generic file names (agent.md, settings.json, ...) that could
silently overwrite a file an adopter already has when they copy a skill into
their own project, and suggests a "castsoftware-" prefix.

Usage:
    python3 .github/scripts/check_naming.py <path> [<path> ...]            report only
    python3 .github/scripts/check_naming.py <path> [<path> ...] --fix      rename + notices
    python3 .github/scripts/check_naming.py <path> ... --markdown          PR-comment text

Standard library only; runs on Windows, macOS and Linux. Patterns are read
from .github/naming-check-patterns.json (shared with the CI workflow).
"""

import argparse
import json
import os
import subprocess
import sys

PREFIX = "castsoftware-"
BOT_MARKER = "<!-- naming-check-bot -->"
NOTICE_KEY = "castsoftware community skill"
MERGE_NOTICE = (
    "<!-- castsoftware community skill: "
    "merge this into your existing file; do not overwrite it. -->"
)
GUIDE = ".github/NAMING_GUIDELINES.md"
DEFAULT_PATTERNS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "naming-check-patterns.json"
)


def load_patterns(path):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return (
        {s.lower() for s in data.get("generic_blocklist", [])},
        {s.lower() for s in data.get("exempt", [])},
        [s.replace("\\", "/") for s in data.get("platform_fixed", [])],
    )


def iter_files(paths):
    """Yield every existing file under the given files/folders (skips .git)."""
    seen = set()
    for p in paths:
        if os.path.isfile(p):
            candidates = [p]
        elif os.path.isdir(p):
            candidates = []
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d != ".git"]
                candidates.extend(os.path.join(root, f) for f in files)
        else:
            continue  # deleted or missing in this checkout: ignore
        for c in candidates:
            key = os.path.normpath(c)
            if key not in seen:
                seen.add(key)
                yield c


def norm(path):
    return path.replace("\\", "/")


def is_platform_fixed(path, fixed):
    p = norm(path)
    return any(p == f or p.endswith("/" + f) for f in fixed)


def is_generic(name, blocklist):
    stem = os.path.splitext(name)[0].lower()
    return stem in blocklist


def suggested(path):
    d, name = os.path.split(norm(path))
    new = PREFIX + name
    return d + "/" + new if d else new


def classify(files, blocklist, exempt, fixed):
    renames, fixed_hits, total = [], [], 0
    for f in files:
        total += 1
        name = os.path.basename(f)
        if is_platform_fixed(f, fixed):
            fixed_hits.append(norm(f))
        elif name.lower() in exempt:
            continue
        elif is_generic(name, blocklist):
            renames.append((norm(f), suggested(f)))
    return total, sorted(renames), sorted(fixed_hits)


def q(path):
    return '"' + path.replace('"', '\\"') + '"'


def format_text(total, renames, fixed_hits):
    n = len(renames) + len(fixed_hits)
    out = ["Naming check (informational only - nothing here blocks your PR)",
           "Looked at %d file(s)." % total]
    if n == 0:
        out.append("No naming concerns found.")
        return "\n".join(out)
    out.append("%d thing(s) worth a look:" % n)
    if renames:
        out += ["", "Suggested renames (optional):"]
        out += ["  %s -> %s" % (a, b) for a, b in renames]
    if fixed_hits:
        out += ["", "Fixed by the AI tool, so do not rename - merge, don't overwrite:"]
        out += ["  %s" % p for p in fixed_hits]
    out += ["", "See %s. To apply the renames automatically, run:" % GUIDE,
            "  python3 .github/scripts/check_naming.py <path> --fix"]
    return "\n".join(out)


def format_markdown(total, renames, fixed_hits):
    n = len(renames) + len(fixed_hits)
    out = [BOT_MARKER, "<!-- findings: %d -->" % n,
           "### Naming check (informational only)", "",
           "This is a friendly heads-up, **not a requirement**. Nothing here blocks "
           "your PR or needs approval.", ""]
    if n == 0:
        out.append("No naming concerns found in the changed files.")
        return "\n".join(out)
    out.append("%d thing(s) worth a look. Generic file names can silently overwrite a "
               "file an adopter already has when they copy your skill into their project. "
               "A `castsoftware-` prefix avoids that." % n)
    if renames:
        out += ["", "**Suggested renames (optional)** - run from the repository root:", "",
                "```bash"]
        out += ["git mv %s %s" % (q(a), q(b)) for a, b in renames]
        out.append("```")
    if fixed_hits:
        out += ["", "**Fixed by the AI tool - do not rename, merge instead:**", ""]
        out += ["- `%s`" % p for p in fixed_hits]
        out.append("")
        out.append("Add a one-line note to the file saying it is from a CAST community "
                   "skill and should be merged, not overwritten (see the guide).")
    out += ["", "To apply the renames automatically, run "
            "`python3 .github/scripts/check_naming.py <path-to-your-skill> --fix`. "
            "More details in [NAMING_GUIDELINES.md]"
            "(https://github.com/CAST-Extend/cast-ai-skills/blob/main/%s)." % GUIDE]
    return "\n".join(out)


def git_mv(path, new_path):
    d, old_name = os.path.split(path)
    new_name = os.path.basename(new_path)
    cwd = d or "."
    try:
        subprocess.run(["git", "mv", old_name, new_name], cwd=cwd, check=True,
                       capture_output=True, text=True)
        return "git mv"
    except (subprocess.CalledProcessError, OSError):
        os.rename(path, os.path.join(d, new_name))
        return "rename (not tracked by git)"


def add_merge_notice(path):
    """Insert the one-line merge notice at the top of a Markdown file."""
    if not path.lower().endswith(".md"):
        return ("not added: this file type cannot hold a comment safely "
                "(JSON would break) - mention the merge note in your skill README instead")
    with open(path, "rb") as fh:
        raw = fh.read()
    bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
    body = raw[len(bom):]
    head = body[:400].decode("utf-8", "replace").lower()
    if NOTICE_KEY in head:
        return "notice already present"
    if body.startswith(b"---"):
        return "not added: file starts with front matter - add the note manually below it"
    eol = b"\r\n" if b"\r\n" in body[:2000] else b"\n"
    with open(path, "wb") as fh:
        fh.write(bom + MERGE_NOTICE.encode("utf-8") + eol + body)
    return "merge notice added"


def run_fix(renames, fixed_hits):
    for old, new in renames:
        if os.path.exists(new):
            print("skipped  %s (%s already exists)" % (old, new))
            continue
        how = git_mv(old, new)
        print("renamed  %s -> %s  [%s]" % (old, new, how))
    for p in fixed_hits:
        print("warning  %s is fixed by the AI tool - NOT renamed. Merge, don't overwrite." % p)
        print("         %s" % add_merge_notice(p))
    if renames:
        print("\nRemember to update any file in your skill that references a renamed file.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Advisory check for generic file names in community skills.")
    ap.add_argument("paths", nargs="+", help="files or folders to check")
    ap.add_argument("--fix", action="store_true",
                    help="rename flagged files with git mv and add merge notices to platform-fixed files")
    ap.add_argument("--markdown", action="store_true", help="print PR-comment text (report only)")
    ap.add_argument("--patterns", default=DEFAULT_PATTERNS, help="path to naming-check-patterns.json")
    args = ap.parse_args(argv)

    try:
        blocklist, exempt, fixed = load_patterns(args.patterns)
    except (OSError, ValueError) as exc:
        print("Could not read patterns file: %s" % exc, file=sys.stderr)
        return 2

    total, renames, fixed_hits = classify(iter_files(args.paths), blocklist, exempt, fixed)

    if args.fix:
        print(format_text(total, renames, fixed_hits))
        print("")
        run_fix(renames, fixed_hits)
    elif args.markdown:
        print(format_markdown(total, renames, fixed_hits))
    else:
        print(format_text(total, renames, fixed_hits))
    return 0  # advisory only: never a failure


if __name__ == "__main__":
    sys.exit(main())
