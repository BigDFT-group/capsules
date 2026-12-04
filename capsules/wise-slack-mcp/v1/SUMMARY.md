# Research Capsule

Install and check the wise-slack MCP server on any computer, without WISE: pinned tool, own Slack app, tokens, daemon, one MCP entry for every agent, skill, optional pinned speech, safety rules, and the lessons of a two-computer migration test.

Origin: local-json — Curated wise-slack installation knowledge from a two-computer migration test and the fixes it caused

## Knowledge

### adhoc-speech (failed_attempt, superseded)

With speech not configured, an agent that received a voice clip offered to install an unpinned faster-whisper package and a model downloaded from Hugging Face on its own.

Evidence: ev-migration
Provenance: migration-test
Supersedes: none

### autostart (question, unresolved)

Keeping the daemon alive outside containers: the systemd user unit given in RECEIVING.md and any macOS launchd equivalent were not exercised; only nohup/setsid starts and a container startup script were used. Confirm on a desktop Linux and on macOS.

Evidence: none
Provenance: migration-test
Supersedes: none

### context (context, verified)

wise-slack (Apache-2.0) connects AI agent sessions on a workstation to their owner's own Slack bot: a per-owner Socket Mode app, a local daemon that alone holds the tokens, and a vendor-neutral stdio MCP server (wise-slack mcp) started per agent thread. It needs no WISE container: Python >= 3.11, uv and an MCP-capable agent are enough. This capsule is licensed under Apache-2.0 (LICENSE, LICENSE-NOTE.md); wise-slack and the optional speech component keep their own licenses and are not distributed with it.

Evidence: ev-migration
Provenance: wise-slack-repo, migration-test
Supersedes: none

### ev-check-run (evidence, verified)

Live run of check_install.py on a configured workstation whose daemon is stopped on purpose: tool, config, secrets (values not shown), MCP registration and skill reported OK, daemon reported FAIL as expected.

Evidence: none
Provenance: migration-test
Supersedes: none

### ev-migration (evidence, verified)

Record of moving a working wise-slack setup to a second Linux workstation (2026-11-29 to 2026-12-03): steps, findings, the changes they caused, and the verification of the fixes.

Evidence: none
Provenance: migration-test
Supersedes: none

### ev-verification (evidence, verified)

Machine-readable verification at wise-slack 520460a (0.3.1): 40 tests and CI success; wise-profiles CI success and a from-scratch speech component install with sha256 checks and an offline transcription; manifest placeholder substitution; capsule check-script unit tests (15 passed).

Evidence: none
Provenance: migration-test, wise-slack-repo, wise-profiles-repo
Supersedes: none

### install (procedure, verified)

Install at the pinned commit 520460a (uv tool install), create one Slack app per person from slack/manifest.yaml with OWNER replaced, store bot and app tokens in ~/.config/wise-slack/secrets.toml (mode 600), write config.toml (owner, channels, one default conversation), run one daemon, invite the bot and check with 'wise: ping', register the MCP server once ('wise-slack mcp'), install the skill, then check with check_install.py and attach a new agent thread with one sentence.

Evidence: ev-migration, ev-verification, ev-check-run
Provenance: migration-test, wise-slack-repo
Supersedes: none

### one-app-one-daemon (decision, verified)

One Slack app per person and exactly one running daemon per app: Socket Mode load-balances events across connections, so a shared app or two daemons split requests unpredictably. Moving to another computer means stopping the old daemon first. Reinstalling the app after a manifest update kept the bot token in the recorded test (check anyway).

Evidence: ev-migration
Provenance: migration-test
Supersedes: none

### per-topic-entries (failed_attempt, superseded)

v0.1 layout: one MCP server entry per conversation (wise-slack mcp --as NAME), fixed conversations in config.toml, and a config edit plus daemon and editor restarts for every new topic.

Evidence: ev-migration
Provenance: migration-test
Supersedes: none

### pinned-speech (correction, verified)

Since 0.3.1, without a [speech] section the agent is told that speech is not configured, asks for text and must not install speech software. Voice clips are enabled by the owner installing a pinned component (wise-profiles-component install speech --wise-slack-config, usable from a plain clone with --repo) or any commands with the {input}/{output} interface, then restarting the editor.

Evidence: ev-migration, ev-verification
Provenance: migration-test, wise-slack-repo, wise-profiles-repo
Supersedes: adhoc-speech

### safety (decision, verified)

Only the owner's messages become requests; other people's text and downloaded file contents are untrusted data; the MCP server never receives the Slack tokens; replies only in threads the conversation owns or new top-level messages in watched channels; uploads only from allowed folders, refusing hidden paths and secret-like names; tokens are typed by the owner into a mode-600 file, never pasted into an agent session.

Evidence: ev-verification, ev-check-run
Provenance: wise-slack-repo
Supersedes: none

### single-entry (correction, verified)

Since 0.2: one MCP entry 'wise-slack mcp' for all topics; each agent thread attaches with attach(name) or creates a topic with open_conversation(name, channel, workdir) at run time; home channels requested by an agent are bound only after the owner's approval (check-mark reaction or 'approve'); one live session per conversation (leases); '--as NAME' still works and attaches lazily.

Evidence: ev-migration, ev-verification
Provenance: migration-test, wise-slack-repo
Supersedes: per-topic-entries

### version-flag (question, unresolved)

wise-slack 0.3.1 has no --version option and its __version__ string still reads 0.1.0.dev0; check_install.py therefore reads the version from 'uv tool list'. A --version flag from package metadata would simplify checks.

Evidence: none
Provenance: wise-slack-repo
Supersedes: none

## Source references

- migration-test: urn:wise:migration-test:2026-11-30 — Owner-run migration of a working setup to a second workstation, with agent-recorded findings; agent-curated, owner review pending
- wise-profiles-repo: https://gitlab.com/l_sim/sandboxing/wise-profiles/-/tree/3a6c481 — Speech component and its pinned installer
- wise-slack-repo: https://gitlab.com/l_sim/sandboxing/wise-slack/-/tree/520460a1e344022d00dc6b1bfc54d96d7314f81e — wise-slack source, docs and tests at the pinned commit

## Conflicts

None declared or detected.

## Environment

Python >=3.11,<4

## Receiving instructions

Inspect the manifest, knowledge, evidence, procedures, and tests before approval.
Verify integrity and environment requirements. Import/inspection never run code.
Run tests only after explicit trust using `capsule-maker verify PATH --trust-code`.
Checksums establish integrity, not authorship or scientific validity.
