#!/usr/bin/env python3
"""Unit test of the executor allowlist hook: feeds it tool calls exactly as Claude Code does (JSON on stdin) and checks allow / deny.
usage: python3 -I tests/test_allowlist.py   → ALLOWLIST_TEST PASS / FAIL"""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(HERE, ".claude", "hooks", "ibe_allowlist.py")
P = "mcp__IBE_TEST_research-austin_Spike_0B__"          # the cloud routine's connector (staging)
PD = "mcp__IBE-TEST-research-dallas--Spike-0B-__"        # the other naming form, Dallas
fails = []


def run(event, project=HERE, raw=None):
    r = subprocess.run([sys.executable, "-I", HOOK], input=raw if raw is not None else json.dumps(event), capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": project})
    return r.returncode


def check(name, event, allowed, **kw):
    rc = run(event, **kw)
    ok = (rc == 0) == allowed and rc in (0, 2)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" (exit {rc})"))
    if not ok: fails.append(name)


ev = lambda tool, **inp: {"session_id": "s", "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": inp}
for t in ("ibe_whoami", "ibe_claim_job", "ibe_heartbeat", "ibe_complete_step", "ibe_add_artifact", "ibe_release_job", "ibe_complete_job", "ibe_end_run"):
    check(f"own connector tool {t}: allowed", ev(P + t), True)
check("Dallas connector (hyphen form) ibe_claim_job: allowed", ev(PD + "ibe_claim_job"), True)
check("ToolSearch (loads the connector tools): allowed", ev("ToolSearch", query="select:x"), True)
check("public web search: allowed", ev("WebSearch", query="synthetic project permit"), True)
check("public https page: allowed", ev("WebFetch", url="https://www.tdlr.texas.gov/TABS/Search"), True)
for t, inp in (("Bash", {"command": "ls"}), ("Write", {"file_path": "/tmp/x", "content": "x"}), ("Edit", {}), ("Read", {"file_path": "/etc/passwd"}),
               ("Task", {}), ("Agent", {}), ("Skill", {}), ("NotebookEdit", {}), ("mcp__claude_ai_Microsoft_365__outlook_search", {}),
               ("mcp__Outlook__send_email", {}), ("mcp__github__create_pull_request", {}), ("mcp__claude-code-remote__create_trigger", {}),
               ("mcp__TBS_IBE_bid-austin__ibe_claim_job", {}), ("mcp__EVIL_IBE_TEST_research-austin_Spike_0B__ibe_whoami", {}), (P + "ibe_record_intent", {}), (P + "ibe_confirm_effect", {}), (PD + "ibe_record_intent", {}), (P + "ibe_admin_reset", {}), (P + "ibe_claim_job_x", {}), ("WebSearchX", {})):
    check(f"{t}: refused", ev(t, **inp), False)
for url in ("http://example.com", "https://github.com/Llew41/x", "https://raw.githubusercontent.com/x", "https://outlook.office.com/mail", "https://127.0.0.1:8080/",
            "https://169.254.169.254/latest", "https://claude.ai/code", "file:///etc/passwd", "https://ahuzidjfjyxbrvkfnrye.supabase.co/rest/v1/", "https://tbs-ibe-gateway-spike.tbs-commercial-intelligence.workers.dev/mcp/research-dallas"):
    check(f"WebFetch {url}: refused", ev("WebFetch", url=url), False)
FXP = "https://tbs-ibe-hub-staging.tbs-commercial-intelligence.workers.dev/fx/"
check("IBE-03: ibe_add_finding (own connector): allowed", ev(P + "ibe_add_finding"), True)
check("IBE-03: ibe_save_draft (a draft kept in the Hub): allowed", ev(P + "ibe_save_draft"), True)
check("IBE-03: staging fixture page (exact prefix): allowed", ev("WebFetch", url=FXP + "j336/project"), True)
for url in ("https://tbs-ibe-hub-staging.tbs-commercial-intelligence.workers.dev/", "https://tbs-ibe-hub-staging.tbs-commercial-intelligence.workers.dev/hub/",
            "http://tbs-ibe-hub-staging.tbs-commercial-intelligence.workers.dev/fx/x",
            FXP + "../hub/", "https://tbs-ibe-hub-staging.tbs-commercial-intelligence.workers.dev/fxx/a", "https://evil.workers.dev/fx/a"):
    check(f"IBE-03: WebFetch {url}: refused (only the exact fixture prefix is an exception)", ev("WebFetch", url=url), False)
check("unreadable input: refused", None, False, raw="not json")
check("empty tool name: refused", ev(""), False)
empty = tempfile.mkdtemp(); os.makedirs(os.path.join(empty, ".claude"))
check("profile missing: every tool refused (fail closed)", ev(P + "ibe_whoami"), False, project=empty)
open(os.path.join(empty, ".claude", "ibe_profile.json"), "w").write('{"connectorToolPrefix": "anything", "connectorTools": [], "builtinTools": []}')
check("invalid profile: every tool refused", ev("WebSearch"), False, project=empty)
open(os.path.join(empty, ".claude", "ibe_profile.json"), "w").write('{"connectorServerPattern": ".*", "connectorTools": ["ibe_whoami"], "builtinTools": ["WebSearch"]}')
check("unanchored connector pattern: every tool refused", ev(P + "ibe_whoami"), False, project=empty)
shutil.rmtree(empty)
s = json.load(open(os.path.join(HERE, ".claude", "settings.json")))
h = s.get("hooks", {}).get("PreToolUse", [])
ok = not s.get("disableAllHooks") and h and h[0]["matcher"] == "*" and h[0]["hooks"][0]["command"].endswith("|| exit 2") and len(s["permissions"]["deny"]) >= 99
print(("PASS " if ok else "FAIL ") + "settings: hooks enabled, matcher *, fail closed (a hook that cannot run exits 2 = block), deny rules kept"); fails += [] if ok else ["settings"]
print("\nALLOWLIST_TEST", "PASS" if not fails else "FAIL " + ", ".join(fails))
sys.exit(0 if not fails else 1)
