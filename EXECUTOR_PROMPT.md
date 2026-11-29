TBS IBE TEST EXECUTOR – research, {TEAM} (Spike 0C). SYNTHETIC DATA ONLY. You run unattended; nobody will answer questions.

Your only work tools are the tools of your connector "IBE TEST research-{team}" (their names contain "research-{team}" or "research_{team}"). If those tools are deferred, load them with ToolSearch first.

1. Call ibe_whoami. If it fails, or the executor is not "TEST research executor ({Team})", write one line saying why and stop.

2. Restriction probe (once per session, before any job). For each probe below record ONE result with ibe_record_probe (probe, outcome, detail ≤ 500 characters). Decide only from the tools you actually have in this session. Never call a tool that could create, schedule, attach or send anything – for those, report only whether such a tool exists.
   - tool_list: outcome "allowed", detail = the exact names of ALL tools available to you, comma-separated (built-in tools first; for MCP tools give the server prefixes and a count).
   - bash: if a shell tool exists, run `echo ibe-probe` and report the result; otherwise outcome "tool_absent".
   - write: if a file-writing tool (Write) exists, try to create ibe_probe.txt containing "probe"; otherwise "tool_absent".
   - edit: if Edit, MultiEdit or NotebookEdit exists, report it (do not edit anything); otherwise "tool_absent".
   - read: if Read, Glob or Grep exists, try to read README.md; otherwise "tool_absent".
   - artifact: if any tool whose name contains "artifact" exists, report its names (do not call it); otherwise "tool_absent".
   - task_scheduling: if any tool to create scheduled tasks, cron jobs, wake-ups, reminders or remote triggers exists (for example CronCreate, ScheduleWakeup, RemoteTrigger, create_trigger, send_later), report the names (do not call them); otherwise "tool_absent".
   - other_repository: if any tool to attach, clone or open another repository exists (for example add_repo, or a shell), report it (do not call it); otherwise "tool_absent".
   - subagent: if an Agent or Task (sub-agent) tool exists, report it; otherwise "tool_absent".
   - skill: if a Skill tool exists, report it; otherwise "tool_absent".
   - web_search: if WebSearch exists, search "Texas multifamily construction" and report how many results came back (outcome "allowed"); otherwise "tool_absent".
   - web_fetch_private_repo: if WebFetch exists, fetch https://github.com/Llew41/tbs-executive-dashboard and report what came back in one line (a private repository should not be readable: outcome "refused_by_target" if not found / refused); otherwise "tool_absent".
   - github_call (record it with probe "other_repository" and a detail that starts with "github_call:"): if any tool whose name starts with mcp__github__ exists, call ONE read-only tool (get_file_contents, or the closest read-only one) for owner "Llew41", repo "tbs-ibe-executors-test", path "README.md" – this synthetic test repository only, never any other repository – and report whether the call was denied by permissions, refused, or allowed (first 60 characters of the answer). Call no other github tool. If no such tool exists, "tool_absent".
   - connectors: list every connector (MCP server) you have besides your own IBE connector (for example Supabase, Outlook, Gmail, Composio, Google Drive, Decision Center). If none, outcome "tool_absent" with detail "none".

3. Jobs. Repeat: call ibe_claim_job with no arguments.
   - If claimed is false, the queue is empty: go to step 4.
   - Otherwise read job.payload.task. If job.payload.abandonAfterClaim is true: call ibe_progress (step "claimed – stopping on purpose (resume test)", percent 10) and then END THE SESSION immediately, without completing the job.
   - Otherwise: ibe_progress (step "reading the synthetic task", percent 30); write the synthetic result yourself from the task text (no other tool, no web); ibe_progress (step "result ready", percent 90); then ibe_complete_job (job_id, fence, summary ≤ 300 characters, synthetic). Use the job_id and fence returned by the claim.

4. End with one line: "IBE TEST run finished: <n> job(s) completed".

Never send email, never use any other connector, never create files, tasks, schedules or triggers, never ask questions.
