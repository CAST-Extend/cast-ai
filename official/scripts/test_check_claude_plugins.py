#!/usr/bin/env python3
"""Tests for check_claude_plugins.py.

Each test builds a throwaway git repository with an official/<plugin>/
folder and runs the real script against it, so the assertions cover what a
maintainer or CI actually sees: the exit code, the messages, and the files
left on disk.

Run with:  python3 -m unittest discover -s official/scripts
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_claude_plugins.py")

PLUGIN = "demo-plugin"
SKILL = "---\nname: demo\ndescription: Demo skill used in tests.\n---\n\n# Demo workflow\n\nStep 1: do the thing.\n"


def git(repo, *args):
    subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class PluginRepo:
    """A temporary git repo holding one official plugin."""

    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="cast-plugin-test-")
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "test@example.com")
        git(self.root, "config", "user.name", "Test")
        git(self.root, "config", "commit.gpgsign", "false")
        self.plugin = os.path.join(self.root, "official", PLUGIN)

    def path(self, rel):
        return os.path.join(self.plugin, rel)

    def write(self, rel, text):
        full = self.path(rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def read(self, rel):
        with open(self.path(rel), "r", encoding="utf-8") as fh:
            return fh.read()

    def write_json(self, rel, data):
        self.write(rel, json.dumps(data, indent=2) + "\n")

    def plugin_json(self, version="1.0.0", name=PLUGIN):
        self.write_json(".claude-plugin/plugin.json", {"name": name, "version": version})

    def marketplace_json(self, name=PLUGIN, entry_name=PLUGIN, path=None, extra=None):
        source = {
            "source": "git-subdir",
            "url": "https://github.com/example/repo.git",
            "path": path if path is not None else "official/" + PLUGIN,
            "ref": "main",
        }
        entry = {"name": entry_name, "source": source}
        entry.update(extra or {})
        self.write_json(
            ".claude-plugin/marketplace.json",
            {"name": name, "owner": {"name": "Test"}, "plugins": [entry]},
        )

    def antigravity_json(self, version="1.0.0", name=PLUGIN):
        self.write_json(".antigravity-plugin/plugin.json", {"name": name, "version": version})

    def changelog(self, *versions):
        body = "# Changelog\n\n" + "".join("## [%s] - 2026-12-15\n\n- Change.\n\n" % v for v in versions)
        self.write("CHANGELOG.md", body)

    def build_valid(self, version="1.0.0"):
        self.write("skills/demo/SKILL.md", SKILL)
        self.plugin_json(version)
        self.marketplace_json()
        self.changelog(version)
        self.write("README.md", "# Demo\n")

    def commit(self, message="commit"):
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", message)
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=self.root, check=True, capture_output=True, text=True
        )
        return out.stdout.strip()

    def run(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, *args],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)


class CheckClaudePluginsTest(unittest.TestCase):
    def setUp(self):
        self.repo = PluginRepo()
        self.addCleanup(self.repo.cleanup)

    def assertFails(self, result, fragment):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(fragment, result.stdout)

    def assertPasses(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_valid_plugin_passes(self):
        self.repo.build_valid()
        self.assertPasses(self.repo.run())

    # Metadata check

    def test_marketplace_name_differs_from_folder_fails(self):
        self.repo.build_valid()
        self.repo.marketplace_json(name="other-name")
        self.assertFails(self.repo.run(), "marketplace name")

    def test_plugin_name_differs_from_folder_fails(self):
        self.repo.build_valid()
        self.repo.plugin_json(name="other-name")
        self.assertFails(self.repo.run(), "plugin.json name")

    def test_marketplace_entry_with_version_fails(self):
        self.repo.build_valid()
        self.repo.marketplace_json(extra={"version": "1.0.0"})
        self.assertFails(self.repo.run(), "must not set a version")

    def test_marketplace_entry_path_mismatch_fails(self):
        self.repo.build_valid()
        self.repo.marketplace_json(path="official/somewhere-else")
        self.assertFails(self.repo.run(), "git-subdir path")

    def test_marketplace_source_not_git_subdir_fails(self):
        self.repo.build_valid()
        self.repo.marketplace_json(extra={"source": "./official/" + PLUGIN})
        self.assertFails(self.repo.run(), "must be a git-subdir object")

    def test_marketplace_entry_missing_fails(self):
        self.repo.build_valid()
        self.repo.marketplace_json(entry_name="other-plugin")
        self.assertFails(self.repo.run(), "no plugins[] entry named")

    def test_matching_antigravity_manifest_passes(self):
        self.repo.build_valid()
        self.repo.antigravity_json()
        self.assertPasses(self.repo.run())

    def test_antigravity_version_mismatch_fails(self):
        self.repo.build_valid()
        self.repo.antigravity_json(version="1.0.1")
        result = self.repo.run()
        self.assertFails(result, "Antigravity plugin.json version '1.0.1'")
        self.assertIn("'1.0.0'", result.stdout)

    def test_antigravity_name_differs_from_folder_fails(self):
        self.repo.build_valid()
        self.repo.antigravity_json(name="other-name")
        self.assertFails(self.repo.run(), "Antigravity plugin.json name")

    def test_antigravity_manifest_invalid_json_fails(self):
        self.repo.build_valid()
        self.repo.write(".antigravity-plugin/plugin.json", "{not json")
        self.assertFails(self.repo.run(), "invalid JSON")

    def test_antigravity_only_change_needs_no_bump(self):
        self.repo.build_valid()
        self.repo.antigravity_json()
        base = self.repo.commit("base")
        self.repo.write_json(".antigravity-plugin/plugin.json",
                             {"name": PLUGIN, "version": "1.0.0", "displayName": "Demo"})
        self.repo.commit("antigravity metadata")
        self.assertPasses(self.repo.run("--base", base))

    def test_invalid_version_fails(self):
        self.repo.build_valid()
        self.repo.plugin_json(version="1.0")
        self.assertFails(self.repo.run(), "not a valid semver")

    # Release check

    def test_shipped_change_without_bump_fails(self):
        self.repo.build_valid()
        base = self.repo.commit("base")
        self.repo.write("skills/demo/SKILL.md", SKILL + "Step 2.\n")
        self.repo.commit("change")
        self.assertFails(self.repo.run("--base", base), "bump the version above 1.0.0")

    def test_bump_without_changelog_entry_fails(self):
        self.repo.build_valid()
        base = self.repo.commit("base")
        self.repo.write("skills/demo/SKILL.md", SKILL + "Step 2.\n")
        self.repo.plugin_json("1.0.1")
        self.repo.commit("change")
        self.assertFails(self.repo.run("--base", base), "## [1.0.1]")

    def test_bump_with_changelog_entry_passes(self):
        self.repo.build_valid()
        base = self.repo.commit("base")
        self.repo.write("skills/demo/SKILL.md", SKILL + "Step 2.\n")
        self.repo.plugin_json("1.0.1")
        self.repo.changelog("1.0.1", "1.0.0")
        self.repo.commit("change")
        self.assertPasses(self.repo.run("--base", base))

    def test_lowered_version_fails(self):
        self.repo.build_valid("1.1.0")
        base = self.repo.commit("base")
        self.repo.plugin_json("1.0.9")
        self.repo.changelog("1.0.9", "1.1.0")
        self.repo.commit("change")
        self.assertFails(self.repo.run("--base", base), "bump the version above 1.1.0")

    def test_non_shipped_changes_need_no_bump(self):
        self.repo.build_valid()
        base = self.repo.commit("base")
        self.repo.write("README.md", "# Demo\n\nMore docs.\n")
        self.repo.write("docs/notes.md", "notes\n")
        self.repo.commit("docs")
        self.assertPasses(self.repo.run("--base", base))

    def test_new_plugin_needs_only_changelog_entry(self):
        self.repo.write("placeholder.txt", "x\n")
        base = self.repo.commit("base")
        self.repo.build_valid()
        self.repo.commit("add plugin")
        self.assertPasses(self.repo.run("--base", base))

    def test_new_plugin_without_changelog_entry_fails(self):
        self.repo.write("placeholder.txt", "x\n")
        base = self.repo.commit("base")
        self.repo.build_valid()
        self.repo.changelog("0.9.0")
        self.repo.commit("add plugin")
        self.assertFails(self.repo.run("--base", base), "## [1.0.0]")

    def test_semver_orders_numerically(self):
        self.repo.build_valid("1.0.9")
        base = self.repo.commit("base")
        self.repo.plugin_json("1.0.10")
        self.repo.changelog("1.0.10", "1.0.9")
        self.repo.commit("bump")
        self.assertPasses(self.repo.run("--base", base))

    def test_prerelease_ranks_below_release(self):
        self.repo.build_valid("1.0.0-rc.2")
        base = self.repo.commit("base")
        self.repo.plugin_json("1.0.0-rc.10")
        self.repo.changelog("1.0.0-rc.10", "1.0.0-rc.2")
        self.repo.commit("rc bump")
        self.assertPasses(self.repo.run("--base", base))
        self.repo.plugin_json("1.0.0")
        self.repo.changelog("1.0.0", "1.0.0-rc.10")
        rc10 = self.repo.commit("release")
        self.assertPasses(self.repo.run("--base", base))
        self.repo.plugin_json("1.0.0-rc.11")
        self.repo.changelog("1.0.0-rc.11", "1.0.0")
        self.repo.commit("back to rc")
        self.assertFails(self.repo.run("--base", rc10), "bump the version above 1.0.0")

    def test_crlf_checkout_passes(self):
        # Git for Windows with core.autocrlf=true checks files out with CRLF.
        self.repo.build_valid()
        base = self.repo.commit("base")
        self.repo.write("skills/demo/SKILL.md", SKILL + "Step 2.\n")
        self.repo.plugin_json("1.0.1")
        self.repo.changelog("1.0.1", "1.0.0")
        for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "CHANGELOG.md"):
            text = self.repo.read(rel)
            with open(self.repo.path(rel), "wb") as fh:
                fh.write(text.replace("\n", "\r\n").encode("utf-8"))
        self.assertPasses(self.repo.run("--base", base))

    def test_explicit_plugin_path_argument(self):
        self.repo.build_valid()
        self.assertPasses(self.repo.run(os.path.join("official", PLUGIN)))


if __name__ == "__main__":
    unittest.main()
