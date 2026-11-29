#!/usr/bin/env python3
"""IBE-02 executor tool allowlist – Claude Code PreToolUse hook (matcher "*", onFailure "block").
Deny by default: a tool call goes ahead only if the tool is listed in .claude/ibe_profile.json (the executor's own IBE connector tools and
public web research). Any other tool – shell, files, other connectors (Outlook, Drive, GitHub …), subagents, skills, scheduling – is refused.
Fail closed: unreadable input, a missing or invalid profile, or any error refuses the call. This is enforced by Claude Code itself, not by the
model: it is not a self-reported check. The gateway verifies that this file, the profile and settings.json are the verified versions."""
import json, os, re, sys


def deny(reason):
    sys.stderr.write("IBE executor profile: " + reason + "\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "IBE executor profile: " + reason}}))
    sys.exit(2)


def main():
    try:
        event = json.load(sys.stdin)
        tool = event["tool_name"]
        if not isinstance(tool, str) or not tool: raise ValueError
    except Exception:
        deny("unreadable tool call – refused")
    base = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        prof = json.load(open(os.path.join(base, ".claude", "ibe_profile.json")))
        server, ctools, builtins = prof["connectorServerPattern"], set(prof["connectorTools"]), set(prof["builtinTools"])
        # the executor's own gateway connector only: an anchored pattern that names the IBE research connectors explicitly
        if not (isinstance(server, str) and server.startswith("^") and server.endswith("$") and "IBE" in server and "research" in server): raise ValueError
        server = re.compile(server)
    except Exception:
        deny("profile missing or invalid – every tool refused")
    m = re.fullmatch(r"mcp__(.+)__([a-z_]+)", tool)
    if m and server.fullmatch(m.group(1)) and m.group(2) in ctools: sys.exit(0)
    if tool in builtins:
        if tool == "WebFetch":
            url = str((event.get("tool_input") or {}).get("url") or "").lower()
            host = re.sub(r"^[a-z]+://", "", url).split("/")[0]
            # the only exception to webFetchDeny: an exact https prefix including its path (e.g. the staging fixture pages); a host such as
            # "<allowed host>.evil.example" or the same host with another path never matches
            if any(url.startswith(p_.lower()) and p_.lower().startswith("https://") and p_.count("/") >= 4 for p_ in prof.get("webFetchAllowPrefix", [])) and ".." not in url:
                sys.exit(0)
            if not url.startswith("https://") or any(host == d.rstrip(".") or host.endswith("." + d.rstrip(".")) or host.startswith(d) for d in prof.get("webFetchDeny", [])):
                deny(f"WebFetch to {host or 'this address'} is not allowed (public https sources only)")
        sys.exit(0)
    deny(f"tool {tool[:80]} is not allowed for this executor")


if __name__ == "__main__":
    try: main()
    except SystemExit: raise
    except Exception: deny("hook error – refused")
