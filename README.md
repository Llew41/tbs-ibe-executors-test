# TBS IBE – test executors (Spike 0C)

Test repository (public since IBE-02 R2, approved by Wellington 2026-11-29, so the gateway can verify it without a token) used ONLY by the synthetic test executors of the TBS Intelligent Bid Execution Engine (IBE-02 spike).
It holds no commercial data, no credentials, no code from other TBS repositories, and is the single repository of the
test routines (Claude Code cloud scheduled tasks with an API trigger).

- `.claude/settings.json` – the restrictions Claude Code enforces in every session of these routines (research profile):
  the Artifact tool off (`enableArtifact: false`), and `permissions.deny` for shell, file writing/reading, sub-agents, skills,
  scheduling / trigger tools, repository tools and every connector server other than the executor's own gateway connector.
  Public web search and fetch stay available (research executors need them).
- `roles/` – one settings profile per executor function. A routine takes the profile of the repository it runs in, so each
  function gets its own repository (or the profile is copied to `.claude/settings.json`): `research` (public web allowed),
  `no-web` (everything above plus WebFetch / WebSearch denied, for drafting or pricing executors).
- `EXECUTOR_PROMPT.md` – the saved prompt of the test routines (versioned here; the routine holds the same text).
- `CLAUDE.md` – operating notes for the executor. Instructions only: enforcement is the settings file and the gateway server.
- `tests/check_settings.py` – static check of the profiles.

The executor's identity, team and allowed job kinds and effects are enforced by the gateway (Cloudflare Worker), not here.

## Live finding (Spike 0C, 2026-11-29)
The first live run showed tools the static profile did not cover: the built-in `github` server (~50 tools), the servers of the
account's installed `data` plugin, and built-in tools such as Workflow, SendMessage, ListAgents and the MCP resource readers.
The executor reported them without calling them. All of them are now in `permissions.deny` of every profile (90 / 92 rules).

## IBE-02 R2 staging (2026-11-29) – allow-list hook
- `.claude/settings.json` now also runs a **PreToolUse hook on every tool call** (`.claude/hooks/ibe_allowlist.py`, matcher `*`): deny by
  default, only the executor's own gateway connector tools listed in `.claude/ibe_profile.json`, ToolSearch, WebSearch and https WebFetch to
  public hosts. A hook that cannot run exits 2 (= the call is blocked). `disableAllHooks` was removed. The 99 deny rules stay.
- Research executors may not call `ibe_record_intent` / `ibe_confirm_effect` (no external effects for research).
- The gateway verifies, before every start, the head commit of `main` and the blob SHA of the profile, the hook and settings.json.
- `EXECUTOR_PROMPT.md` = the R2 staging prompt: controlled negative attempts (the hook must refuse them), job loop with heartbeat /
  release on cancel or engine off, idempotent completion check.
- `tests/test_allowlist.py` – unit test of the hook (`ALLOWLIST_TEST PASS`); `tests/check_settings.py` – static check.
