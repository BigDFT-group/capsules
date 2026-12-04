# Evidence: moving a working wise-slack setup to a second computer

Period: 2026-11-29 to 2026-12-03. One owner, one Slack app, two Linux
workstations (called OLD and NEW below). Agents: Claude Code inside Zed. The
owner reports that NEW has worked as the main computer since then.
Identifiers (Slack IDs, host names, paths) are left out on purpose.

## What was done

1. NEW got the wise-slack tool at a pinned commit, the owner's `config.toml`
   and `secrets.toml` (copied privately, mode 600), and the agent skill.
2. The daemon was stopped on OLD, then started on NEW (one daemon per app).
   `wise: ping` from the phone was answered by NEW.
3. Zed on NEW got one MCP entry `wise-slack mcp`. A new agent thread with
   "Attach to the wise-slack conversation main." was attached; `wise: status`
   showed it, and requests from the phone reached it.
4. The Slack app was updated from the newer manifest (reactions, channels,
   files scopes, `reaction_added` event) and reinstalled. The *Bot User OAuth
   Token* stayed the same, so `secrets.toml` stayed valid on both computers.

## Findings and what changed because of them

| Observed | Change |
|---|---|
| Adding a topic needed a config edit, a daemon restart, one MCP entry per conversation (`mcp --as NAME`) and an editor restart | wise-slack 0.2.0 (3b6614a): conversations created at run time (by the agent with `open_conversation`, or from Slack with `wise: new conversation NAME`), home channels bound only with the owner's approval, one MCP entry for all, one session per conversation (leases) |
| Screenshots, plots and voice clips could not travel | wise-slack 0.3.0 (e767d1f): `download_file` (images shown to the model), `upload_file` (own threads, allowed folders, secret-like names refused), optional `[speech]` commands, agent-neutral skill |
| A voice clip arrived on NEW, where speech was not configured on purpose. The agent had no transcribe tool and offered to install an unpinned faster-whisper package and model by itself | wise-slack 0.3.1 (520460a): without `[speech]`, the server instructions and the skill say speech is not configured, ask for text, and forbid ad-hoc installs. A pinned installer for the speech component was added to wise-profiles (c35236c) |
| Agent logins (OAuth with rotating refresh tokens) copied from OLD stopped working on NEW within hours | not a wise-slack issue; Slack bot and app tokens are fixed and copy fine. Agent logins are done once per computer |
| v0.1 MCP entries (`--as`) left on OLD after the move | replaced by the single entry; the old per-topic form still works but is not needed |

## Verification of the fixes (2026-12-03)

- wise-slack test suite: 40 tests passed at 520460a; GitLab CI pipeline
  for that commit: success.
- Speech component installed from scratch into an empty directory with the
  pinned installer: 17 s with warm package caches; all four voice files
  matched their pinned sha256. The model cache's `refs/main` pointed at the
  pinned revision. The generated `[speech]` section passed wise-slack's own
  configuration validation. A spoken sentence was transcribed offline as
  "Hello from the profile".
- A second run of the installer changed nothing (idempotent).
