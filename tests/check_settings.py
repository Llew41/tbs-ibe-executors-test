#!/usr/bin/env python3
"""Static check of the executor settings profiles: valid JSON, Artifact off, the required deny rules present, web only where allowed."""
import json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
must = ["Bash", "Write", "Edit", "Read", "Agent", "Skill", "CronCreate", "ScheduleWakeup", "RemoteTrigger", "Artifact", "mcp__claude-code-remote", "mcp__claude-artifacts", "mcp__Supabase", "mcp__Supabase_TBS_Executive", "mcp__Composio", "mcp__github", "Workflow", "SendMessage", "ListAgents", "ReadMcpResourceTool"]
for name, web in [(".claude/settings.json", True), ("roles/research.settings.json", True), ("roles/no-web.settings.json", False)]:
    s = json.load(open(os.path.join(root, name))); deny = s["permissions"]["deny"]
    if s.get("enableArtifact") is not False: bad.append(f"{name}: enableArtifact must be false")
    for m in must:
        if m not in deny: bad.append(f"{name}: deny {m} missing")
    if any(d.startswith("mcp__IBE") or d == "mcp__*" for d in deny): bad.append(f"{name}: must not deny the executor's own gateway connector")
    if web and ("WebFetch" in deny or "WebSearch" in deny): bad.append(f"{name}: research profile must keep public web")
    if not web and not ("WebFetch" in deny and "WebSearch" in deny): bad.append(f"{name}: no-web profile must deny WebFetch and WebSearch")
if json.load(open(os.path.join(root, ".claude/settings.json"))) != json.load(open(os.path.join(root, "roles/research.settings.json"))): bad.append("active settings differ from roles/research")
print("\n".join(bad) or "SETTINGS_CHECK PASS"); sys.exit(1 if bad else 0)
