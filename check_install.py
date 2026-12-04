# SPDX-License-Identifier: Apache-2.0
"""Check a wise-slack installation without changing anything.

Usage: python3 check_install.py [--home DIR] [--no-daemon]

Prints one line per check (OK / WARN / FAIL) and exits with 1 if any check
fails. Reads files and runs `wise-slack status` / `uv tool list` only.
Token values are never printed: only their presence, prefix kind and the file
permissions are reported.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

PINNED = (0, 3, 1)
OK, WARN, FAIL = "OK", "WARN", "FAIL"


def check_tool(which=shutil.which, run=subprocess.run) -> tuple[str, str]:
    exe = which("wise-slack")
    if not exe:
        return FAIL, "wise-slack not on PATH (step 1; or ~/.local/bin missing from PATH)"
    version = None
    if which("uv"):
        out = run(["uv", "tool", "list"], capture_output=True, text=True).stdout
        m = re.search(r"^wise-slack v(\d+)\.(\d+)\.(\d+)", out, re.M)
        version = tuple(int(x) for x in m.groups()) if m else None
    if version is None:
        helptext = run([exe, "--help"], capture_output=True, text=True).stdout
        if "list" in helptext:
            return WARN, f"{exe}: version unknown (>= 0.2: has 'list'); pinned {'.'.join(map(str, PINNED))}"
        return FAIL, f"{exe}: v0.1 (no 'list' subcommand); upgrade (step 1)"
    v = ".".join(map(str, version))
    if version < PINNED:
        return WARN, f"{exe}: v{v}, older than the pinned {'.'.join(map(str, PINNED))}"
    return OK, f"{exe}: v{v}"


def check_config(path: Path) -> tuple[str, str]:
    if not path.is_file():
        return FAIL, f"{path} missing (step 4)"
    try:
        cfg = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        return FAIL, f"{path}: not valid TOML ({e})"
    problems = []
    if not re.fullmatch(r"[UW][A-Z0-9]{6,}", str(cfg.get("owner", ""))) or cfg.get("owner") == "U00000000":
        problems.append("owner is not your Slack member ID")
    chans = cfg.get("channels", [])
    if not chans or "C00000000" in chans:
        problems.append("channels still empty or the example ID")
    convs = cfg.get("conversations", {})
    defaults = [n for n, c in convs.items() if c.get("default")]
    if len(defaults) != 1:
        problems.append(f"exactly one conversation needs default = true (found {len(defaults)})")
    for n, c in convs.items():
        wd = c.get("workdir")
        if wd and not Path(os.path.expanduser(wd)).is_dir():
            problems.append(f"workdir of {n} does not exist: {wd}")
    if problems:
        return FAIL, f"{path}: " + "; ".join(problems)
    return OK, f"{path}: owner set, {len(chans)} channel(s), default conversation {defaults[0]}"


def check_secrets(path: Path) -> tuple[str, str]:
    if not path.is_file():
        return FAIL, f"{path} missing (step 3)"
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode & 0o077:
        return FAIL, f"{path}: mode {mode:o}, must be 600 (chmod 600); the daemon refuses it"
    try:
        sec = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError:
        return FAIL, f"{path}: not valid TOML (contents not shown)"
    problems = []
    bot, app = str(sec.get("bot_token", "")), str(sec.get("app_token", ""))
    if bot.startswith("xoxp-"):
        problems.append("bot_token is a USER token (xoxp-): use the Bot User OAuth Token")
    elif not bot.startswith("xoxb-") or bot.endswith("..."):
        problems.append("bot_token missing or still the placeholder")
    if not app.startswith("xapp-") or app.endswith("..."):
        problems.append("app_token missing or still the placeholder")
    if problems:
        return FAIL, f"{path}: " + "; ".join(problems)
    return OK, f"{path}: mode 600, bot and app tokens present (values not shown)"


def check_daemon(run=subprocess.run) -> tuple[str, str]:
    try:
        r = run(["wise-slack", "status"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as e:
        return FAIL, f"wise-slack status failed: {e}"
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()
        return FAIL, "daemon not reachable (step 5): " + (msg[-1] if msg else "no output")
    return OK, "daemon reachable"


def _mentions_server(text: str) -> bool:
    """A 'wise-slack' entry whose arguments include 'mcp' (tolerates JSON comments)."""
    return bool(re.search(r'"wise-slack[^"]*"\s*:\s*\{[^}]*"mcp"', text, re.S))


def find_registrations(home: Path) -> list[str]:
    found = []
    zed = home / ".config/zed/settings.json"
    if zed.is_file() and _mentions_server(zed.read_text(errors="replace")):
        per_topic = re.findall(r'"args"\s*:\s*\[\s*"mcp"\s*,\s*"--as"', zed.read_text(errors="replace"))
        found.append("Zed" + (f" ({len(per_topic)} per-topic --as entries: one 'mcp' entry is enough)" if per_topic else ""))
    claude = home / ".claude.json"
    if claude.is_file():
        try:
            data = json.loads(claude.read_text())
            servers = dict(data.get("mcpServers", {}))
            for proj in data.get("projects", {}).values():
                servers.update(proj.get("mcpServers", {}) or {})
            if any("wise-slack" in json.dumps(v) for v in servers.values()):
                found.append("Claude Code")
        except (json.JSONDecodeError, AttributeError):
            pass
    codex = home / ".codex/config.toml"
    if codex.is_file():
        try:
            if "wise-slack" in tomllib.loads(codex.read_text()).get("mcp_servers", {}):
                found.append("Codex")
        except tomllib.TOMLDecodeError:
            pass
    for oc in (home / ".config/opencode/opencode.json", Path("opencode.json")):
        if oc.is_file() and '"wise-slack"' in oc.read_text(errors="replace"):
            found.append(f"OpenCode ({oc})")
    return found


def check_mcp(home: Path) -> tuple[str, str]:
    found = find_registrations(home)
    if not found:
        return WARN, "no MCP registration found in Zed, Claude Code, Codex or OpenCode (step 7)"
    status = WARN if any("per-topic" in f for f in found) else OK
    return status, "registered in: " + ", ".join(found)


def check_skill(home: Path) -> tuple[str, str]:
    for p in (home / ".claude/skills/wise-slack/SKILL.md", home / ".agents/skills/wise-slack/SKILL.md",
              home / ".codex/skills/wise-slack/SKILL.md"):
        if p.is_file():
            text = p.read_text(errors="replace")
            if "Speech is not configured" in text or "speech is not configured" in text:
                return OK, f"skill {p}"
            return WARN, f"skill {p} predates 0.3.1 (re-download it, step 8)"
    return WARN, "wise-slack skill not found (optional, step 8)"


def check_speech(config: Path) -> tuple[str, str]:
    try:
        speech = tomllib.loads(config.read_text()).get("speech")
    except (OSError, tomllib.TOMLDecodeError):
        return WARN, "speech: configuration unreadable"
    if not speech:
        return OK, "speech not configured (optional): voice clips are answered with a request for text"
    missing = [argv[0] for argv in (speech.get("transcribe"), speech.get("speak"))
               if argv and not Path(os.path.expanduser(argv[0])).exists()]
    if missing:
        return FAIL, "speech configured but missing: " + ", ".join(missing)
    return OK, "speech configured: " + ", ".join(k for k in ("transcribe", "speak") if k in speech)


def check_install(home: Path | None = None, daemon: bool = True) -> list[tuple[str, str, str]]:
    home = home or Path.home()
    cfgdir = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "wise-slack"
    results = [("tool", *check_tool()),
               ("config", *check_config(cfgdir / "config.toml")),
               ("secrets", *check_secrets(cfgdir / "secrets.toml"))]
    if daemon:
        results.append(("daemon", *check_daemon()))
    results += [("mcp", *check_mcp(home)), ("skill", *check_skill(home)),
                ("speech", *check_speech(cfgdir / "config.toml"))]
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check a wise-slack installation (read-only).")
    ap.add_argument("--home", type=Path, help="home directory to inspect (default: yours)")
    ap.add_argument("--no-daemon", action="store_true", help="skip the daemon check")
    a = ap.parse_args(argv)
    results = check_install(a.home, daemon=not a.no_daemon)
    home = str(a.home or Path.home())
    for name, status, detail in results:
        print(f"{status:4} {name:8} {detail.replace(home, '~')}")
    return 1 if any(s == FAIL for _, s, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
