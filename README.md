# TBS IBE – test executors (Spike 0C)

Private repository used ONLY by the synthetic test executors of the TBS Intelligent Bid Execution Engine (IBE-02 spike).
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
