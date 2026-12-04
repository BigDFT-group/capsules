# SPDX-License-Identifier: Apache-2.0
"""Portable stdlib tests for check_install.py: temporary homes only, no network,
no Slack, no running daemon."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_install as ci

GOOD_CONFIG = """owner = "U12345678"
channels = ["C12345678"]
trigger = "wise"
[conversations.main]
default = true
reaction = "robot_face"
workdir = "{workdir}"
"""
FAKE_BOT = "xoxb-" + "1" * 12 + "-secretvalue"
FAKE_APP = "xapp-" + "2" * 12 + "-secretvalue"


class Home:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.cfg = self.home / ".config/wise-slack"
        self.cfg.mkdir(parents=True)

    def write_config(self, text=None):
        (self.cfg / "config.toml").write_text(text or GOOD_CONFIG.format(workdir=self.home))

    def write_secrets(self, bot=FAKE_BOT, app=FAKE_APP, mode=0o600):
        p = self.cfg / "secrets.toml"
        p.write_text(f'bot_token = "{bot}"\napp_token = "{app}"\n')
        os.chmod(p, mode)
        return p


class ConfigAndSecrets(unittest.TestCase):
    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def test_good_config(self):
        self.h.write_config()
        status, detail = ci.check_config(self.h.cfg / "config.toml")
        self.assertEqual(status, ci.OK, detail)

    def test_example_values_fail(self):
        self.h.write_config('owner = "U00000000"\nchannels = ["C00000000"]\n[conversations.main]\n')
        status, detail = ci.check_config(self.h.cfg / "config.toml")
        self.assertEqual(status, ci.FAIL)
        self.assertIn("owner", detail)
        self.assertIn("default = true", detail)

    def test_missing_workdir_fails(self):
        self.h.write_config(GOOD_CONFIG.format(workdir="/nonexistent/wise-slack-test"))
        self.assertEqual(ci.check_config(self.h.cfg / "config.toml")[0], ci.FAIL)

    def test_secrets_ok_and_values_never_shown(self):
        p = self.h.write_secrets()
        status, detail = ci.check_secrets(p)
        self.assertEqual(status, ci.OK, detail)
        self.assertNotIn("secretvalue", detail)

    def test_readable_secrets_fail(self):
        p = self.h.write_secrets(mode=0o644)
        status, detail = ci.check_secrets(p)
        self.assertEqual(status, ci.FAIL)
        self.assertIn("600", detail)

    def test_user_token_refused(self):
        p = self.h.write_secrets(bot="xoxp-" + "3" * 12 + "-secretvalue")
        status, detail = ci.check_secrets(p)
        self.assertEqual(status, ci.FAIL)
        self.assertIn("USER token", detail)
        self.assertNotIn("secretvalue", detail)

    def test_placeholders_fail(self):
        p = self.h.write_secrets(bot="xoxb-...", app="xapp-...")
        self.assertEqual(ci.check_secrets(p)[0], ci.FAIL)


class Registrations(unittest.TestCase):
    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def test_zed_with_comments(self):
        zed = self.h.home / ".config/zed/settings.json"
        zed.parent.mkdir(parents=True)
        zed.write_text('// Zed settings\n{\n  // wise-slack\n  "context_servers": {\n'
                       '    "wise-slack": { "command": "/x/wise-slack", "args": ["mcp"], "env": {} }\n  }\n}\n')
        status, detail = ci.check_mcp(self.h.home)
        self.assertEqual(status, ci.OK, detail)
        self.assertIn("Zed", detail)

    def test_per_topic_entries_warn(self):
        zed = self.h.home / ".config/zed/settings.json"
        zed.parent.mkdir(parents=True)
        zed.write_text('{"context_servers": {"wise-slack-main": {"command": "w", "args": ["mcp", "--as", "main"]}}}')
        status, detail = ci.check_mcp(self.h.home)
        self.assertEqual(status, ci.WARN)
        self.assertIn("per-topic", detail)

    def test_codex_and_claude(self):
        (self.h.home / ".codex").mkdir()
        (self.h.home / ".codex/config.toml").write_text('[mcp_servers.wise-slack]\ncommand = "wise-slack"\nargs = ["mcp"]\n')
        (self.h.home / ".claude.json").write_text(
            '{"mcpServers": {"wise-slack": {"command": "wise-slack", "args": ["mcp"]}}}')
        detail = ci.check_mcp(self.h.home)[1]
        self.assertIn("Codex", detail)
        self.assertIn("Claude Code", detail)

    def test_nothing_registered_warns(self):
        self.assertEqual(ci.check_mcp(self.h.home)[0], ci.WARN)


class SkillSpeechTool(unittest.TestCase):
    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def test_old_skill_warns(self):
        p = self.h.home / ".claude/skills/wise-slack/SKILL.md"
        p.parent.mkdir(parents=True)
        p.write_text("---\nname: wise-slack\n---\n")
        self.assertEqual(ci.check_skill(self.h.home)[0], ci.WARN)
        p.write_text("No transcribe tool means speech is not configured on this computer.")
        self.assertEqual(ci.check_skill(self.h.home)[0], ci.OK)

    def test_speech_optional_and_missing_command(self):
        self.h.write_config()
        self.assertEqual(ci.check_speech(self.h.cfg / "config.toml")[0], ci.OK)
        self.h.write_config(GOOD_CONFIG.format(workdir=self.h.home)
                            + '[speech]\ntranscribe = ["/nonexistent/python", "{input}"]\n')
        self.assertEqual(ci.check_speech(self.h.cfg / "config.toml")[0], ci.FAIL)

    def test_tool_versions(self):
        def which(name):
            return "/x/" + name

        def run(argv, **kw):
            out = "wise-slack v0.3.1\n- wise-slack\n" if argv[:2] == ["uv", "tool"] else ""
            return subprocess.CompletedProcess(argv, 0, out, "")
        self.assertEqual(ci.check_tool(which, run)[0], ci.OK)

        def run_old(argv, **kw):
            out = "wise-slack v0.2.0\n" if argv[:2] == ["uv", "tool"] else ""
            return subprocess.CompletedProcess(argv, 0, out, "")
        self.assertEqual(ci.check_tool(which, run_old)[0], ci.WARN)
        self.assertEqual(ci.check_tool(lambda n: None, run)[0], ci.FAIL)

    def test_daemon_down(self):
        def run(argv, **kw):
            return subprocess.CompletedProcess(argv, 1, "", "wise-slack: daemon not reachable at /x/daemon.sock\n")
        status, detail = ci.check_daemon(run)
        self.assertEqual(status, ci.FAIL)
        self.assertIn("not reachable", detail)


if __name__ == "__main__":
    unittest.main()
