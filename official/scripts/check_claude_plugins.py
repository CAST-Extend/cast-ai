#!/usr/bin/env python3
"""Check the Claude Code plugins under official/.

Every folder official/<name>/ that holds .claude-plugin/plugin.json is a
Claude Code plugin; its skills live in skills/<skill>/SKILL.md. For each
plugin this script checks two things:

  metadata  The folder name, the plugin.json name, the marketplace.json name
            and the marketplace entry name all match; the version is semver;
            the marketplace entry sets no version of its own and its
            git-subdir path points at this folder. When the plugin also
            ships .antigravity-plugin/plugin.json, its name must match the
            folder and its version must equal the Claude plugin.json version.
  release   (only with --base) If a file Claude users receive changed since
            the base commit, plugin.json's version must be higher than at the
            base and CHANGELOG.md must have a "## [<version>]" heading.
            Without a bump, Claude Code never offers users the update.

Usage:
    python3 official/scripts/check_claude_plugins.py                  check every plugin
    python3 official/scripts/check_claude_plugins.py <plugin-dir> ... check specific plugins
    python3 official/scripts/check_claude_plugins.py --base origin/main   also check the release rule

Run from anywhere inside the repository. Standard library only; works on
Windows, macOS and Linux. Exits 1 when any check fails, 0 otherwise.
"""

import argparse
import json
import os
import re
import subprocess
import sys

PLUGIN_JSON = ".claude-plugin/plugin.json"
ANTIGRAVITY_JSON = ".antigravity-plugin/plugin.json"
SHIPPED_PATHS = (PLUGIN_JSON, "skills")

SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)

PRERELEASE, RELEASE = 0, 1
NUMERIC_IDENT, ALNUM_IDENT = 0, 1


class Report:
    def __init__(self):
        self.failures = []

    def fail(self, path, message):
        self.failures.append("FAIL %s: %s" % (path, message))


def git(repo_root, *args, check=True):
    result = subprocess.run(
        ["git", *args], cwd=repo_root, capture_output=True, text=True, encoding="utf-8"
    )
    if check and result.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), result.stderr.strip()))
    return result


def find_repo_root():
    try:
        return git(os.getcwd(), "rev-parse", "--show-toplevel").stdout.strip()
    except (RuntimeError, OSError):
        sys.exit("check_claude_plugins: run this from inside the cast-ai-skills git repository")


def rel(repo_root, path):
    return os.path.relpath(path, repo_root).replace(os.sep, "/")


def read_text(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def load_json(path, report, repo_root):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        report.fail(rel(repo_root, path), "file is missing")
    except json.JSONDecodeError as exc:
        report.fail(rel(repo_root, path), "invalid JSON: %s" % exc)
    return None


def parse_semver(value):
    match = SEMVER.match(value) if isinstance(value, str) else None
    if not match:
        return None
    major, minor, patch, pre = match.groups()
    return int(major), int(minor), int(patch), pre


def semver_key(parsed):
    major, minor, patch, pre = parsed
    if pre is None:
        return (major, minor, patch, RELEASE, ())
    idents = tuple(
        (NUMERIC_IDENT, int(part), "") if part.isdigit() else (ALNUM_IDENT, 0, part)
        for part in pre.split(".")
    )
    return (major, minor, patch, PRERELEASE, idents)


def version_of(plugin_json_text):
    try:
        return json.loads(plugin_json_text).get("version")
    except (json.JSONDecodeError, AttributeError):
        return None


def find_plugins(repo_root, paths):
    if paths:
        dirs = [os.path.abspath(p) for p in paths]
    else:
        official = os.path.join(repo_root, "official")
        dirs = [os.path.join(official, n) for n in sorted(os.listdir(official))] if os.path.isdir(official) else []
    return [d for d in dirs if os.path.isfile(os.path.join(d, PLUGIN_JSON))]


def check_metadata(plugin_dir, repo_root, report):
    folder = os.path.basename(plugin_dir)
    folder_rel = rel(repo_root, plugin_dir)
    plugin_path = os.path.join(plugin_dir, PLUGIN_JSON)
    market_path = os.path.join(plugin_dir, ".claude-plugin", "marketplace.json")
    plugin = load_json(plugin_path, report, repo_root)
    market = load_json(market_path, report, repo_root)

    if plugin is not None:
        if plugin.get("name") != folder:
            report.fail(rel(repo_root, plugin_path), "plugin.json name %r must equal the folder name %r" % (plugin.get("name"), folder))
        if parse_semver(plugin.get("version")) is None:
            report.fail(rel(repo_root, plugin_path), "version %r is not a valid semver (use MAJOR.MINOR.PATCH)" % plugin.get("version"))

    check_antigravity_manifest(plugin_dir, repo_root, folder, plugin, report)

    if market is None:
        return
    market_rel = rel(repo_root, market_path)
    if market.get("name") != folder:
        report.fail(market_rel, "marketplace name %r must equal the folder name %r" % (market.get("name"), folder))
    entry = next(
        (e for e in market.get("plugins", []) if isinstance(e, dict) and e.get("name") == folder),
        None,
    )
    if entry is None:
        report.fail(market_rel, "no plugins[] entry named %r" % folder)
        return
    if "version" in entry:
        report.fail(market_rel, "the plugin entry must not set a version; plugin.json owns it")
    source = entry.get("source")
    if not isinstance(source, dict) or source.get("source") != "git-subdir":
        report.fail(market_rel, "the plugin entry source must be a git-subdir object")
    elif source.get("path") != folder_rel:
        report.fail(market_rel, "git-subdir path %r must be %r" % (source.get("path"), folder_rel))


def check_antigravity_manifest(plugin_dir, repo_root, folder, plugin, report):
    # Antigravity users update by reinstalling, so this manifest is not a
    # shipped path for the release rule; it only has to stay in step.
    path = os.path.join(plugin_dir, ANTIGRAVITY_JSON)
    if not os.path.isfile(path):
        return
    manifest = load_json(path, report, repo_root)
    if manifest is None:
        return
    path_rel = rel(repo_root, path)
    if manifest.get("name") != folder:
        report.fail(path_rel, "Antigravity plugin.json name %r must equal the folder name %r" % (manifest.get("name"), folder))
    if plugin is not None and manifest.get("version") != plugin.get("version"):
        report.fail(path_rel, "Antigravity plugin.json version %r must equal the Claude plugin.json version %r" % (manifest.get("version"), plugin.get("version")))


def has_changed_shipped_files(plugin_dir, repo_root, base):
    folder_rel = rel(repo_root, plugin_dir)
    paths = [folder_rel + "/" + p for p in SHIPPED_PATHS]
    if git(repo_root, "diff", "--name-only", base, "--", *paths).stdout.strip():
        return True
    return bool(git(repo_root, "ls-files", "--others", "--exclude-standard", "--", *paths).stdout.strip())


def check_release(plugin_dir, repo_root, base, report):
    folder_rel = rel(repo_root, plugin_dir)
    plugin_rel = folder_rel + "/" + PLUGIN_JSON
    if not has_changed_shipped_files(plugin_dir, repo_root, base):
        return

    try:
        head_version = version_of(read_text(os.path.join(plugin_dir, PLUGIN_JSON)))
    except OSError:
        return
    head = parse_semver(head_version)
    if head is None:
        return

    base_file = git(repo_root, "show", "%s:%s" % (base, plugin_rel), check=False)
    if base_file.returncode == 0:
        base_version = version_of(base_file.stdout)
        base_parsed = parse_semver(base_version)
        if base_parsed is not None and semver_key(head) <= semver_key(base_parsed):
            report.fail(
                plugin_rel,
                "files Claude users receive changed since %s; bump the version above %s "
                "(otherwise users are never offered the update)" % (base, base_version),
            )

    changelog = os.path.join(plugin_dir, "CHANGELOG.md")
    heading = "## [%s]" % head_version
    text = read_text(changelog) if os.path.isfile(changelog) else ""
    if not any(line.startswith(heading) for line in text.splitlines()):
        report.fail(folder_rel + "/CHANGELOG.md", "add a '%s' entry describing this release" % heading)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the Claude Code plugins under official/.")
    parser.add_argument("plugins", nargs="*", help="plugin folders to check (default: every official/*/ plugin)")
    parser.add_argument("--base", help="git ref to compare against for the version-bump and CHANGELOG rule")
    args = parser.parse_args(argv)

    repo_root = find_repo_root()
    plugins = find_plugins(repo_root, args.plugins)
    if not plugins:
        print("No Claude Code plugins found (no official/*/.claude-plugin/plugin.json).")
        return 0

    report = Report()
    for plugin_dir in plugins:
        check_metadata(plugin_dir, repo_root, report)
        if args.base:
            check_release(plugin_dir, repo_root, args.base, report)

    for line in report.failures:
        print(line)
    names = ", ".join(os.path.basename(p) for p in plugins)
    if report.failures:
        print("%d problem(s) in: %s" % (len(report.failures), names))
        return 1
    print("OK: %s" % names)
    return 0


if __name__ == "__main__":
    sys.exit(main())
