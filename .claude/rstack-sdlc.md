# RStack SDLC — Claude Code integration

<!-- owner: RStack developed by Richardson Gunde -->

This project uses RStack for governed SDLC runs. State lives in `.rstack/`.

## Commands (via the sdlc-rstack plugin)

Install once: `/plugin marketplace add richard-devbot/SDLC-rstack` then
`/plugin install sdlc-rstack`. Every command drives the matching `sdlc_*`
tool through the bridge — full list in `plugins/sdlc-rstack/commands/`.

- `/sdlc-start <goal>` — begin a governed run under `.rstack/runs/<id>/`
- `/sdlc-clarify` — capture product-owner answers before planning
- `/sdlc-plan` — build the stage/task graph
- `/sdlc-spec <artifact>` — read/update a stage artifact
- `/sdlc-dor-check` — Definition-of-Ready gate
- `/sdlc-build-next` — claim + prepare the next builder task
- `/sdlc-validate` — read-only validation report
- `/sdlc-approve <artifact> <APPROVED|REJECTED>` — record a human approval
- `/sdlc-decisions` / `/sdlc-decide` — list/add, resolve/waive Decision Queue items
- `/sdlc-delegate <agent> <task>` — spawn an agent as an isolated worker
- `/sdlc-status` — run status, task progress, next recommended action
- `/sdlc-agents` — list package/project agents/skills by domain
- `/sdlc-memory` — search/append episodic project learnings
- `/sdlc-rollback <stage-id>` — restore a stage to its last checkpoint
- `/sdlc-trace` — trace tool calls/results for a task
- `/sdlc-dashboard` — generate a static run dashboard
- `/sdlc-resume` — resume an interrupted run (CLI `pipeline run`, not a tool)
- `/sdlc-orchestrate` — load the orchestrator/builder/validator packet

## Enforcement

The PreToolUse hook in `.claude/settings.json` routes Bash/Write/Edit calls
through `rstack-agents guard`: destructive actions (recursive deletes, force
pushes, publishes, deploys, secret writes, db drops) block until a
`destructive-action:<taskId>` approval exists on the run, and
validator/reviewer/security contexts are read-only. Details:
`docs/integrations/claude-code.md` in the rstack-agents package.

## Context injection

The SessionStart and UserPromptSubmit hooks route through `rstack-agents context`,
which injects a small RStack packet (active run id + current stage, pending
approvals + open decisions, an orchestrator pointer) so the agent stays governed-
run-aware. It never blocks (context hooks can't deny), emits nothing when there is
no active run, and never injects secrets — the packet is structural only.

## Observability

The PostToolUse / PostToolUseFailure / SubagentStart / SubagentStop / PreCompact /
Stop / SessionEnd hooks route through `rstack-agents observe`, which appends a
normalized event to the active run's `events.jsonl` — the same shape Pi writes —
so the Business Hub mirrors your terminal activity, delegated subagents, tool
failures, and context compaction live. `observe` is best-effort: it never blocks
a tool call (always exits 0), redacts secrets, and no-ops when there is no run.

## Notifications

The Notification hook routes through `rstack-agents notify-hook`, which forwards
host notifications to your configured channels (Slack/Teams/Discord/Telegram/
WhatsApp — set `RSTACK_SLACK_WEBHOOK` etc.). Best-effort: never blocks, no-ops
when no channels are configured, and redacts secrets from the message.

## Dashboard

`npx rstack-business` opens the Business Hub on :3008 — run timelines,
stage durations, approvals, alerts, and traceability for every run.
