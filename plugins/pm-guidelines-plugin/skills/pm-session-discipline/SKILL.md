---
name: pm-session-discipline
description: >-
  PM session discipline and audience boundaries: memory versus task lists, lesson capture, session logs, git pull before analysis and reflog-aware checks; plus the boundary scrub for a deliverable that moves from an internal to an external audience (board, client, vendor, another team): remove internal work-item IDs, WIQL, internal URLs, codenames and draft markers before it is shared. Use when managing session state or capturing lessons, or before a deliverable leaves the team.
license: "MIT"
metadata:
  version: "2.0.0"
  model: sonnet
---

# PM session discipline

Read the reference that matches the task before you act; when several match, read each. Full path of each: `${CLAUDE_SKILL_DIR}/references/<file>`.

| When you are... | Read |
|---|---|
| Session state, memory versus tasks, lesson capture, git pull and session logs | [`references/pm-session-discipline.md`](references/pm-session-discipline.md) |
| A deliverable is about to go to a board, client, vendor or another team | [`references/pm-context-boundary.md`](references/pm-context-boundary.md) |

Since v2.0.0 this skill merges 2 former skills (`pm-session-discipline`, `pm-context-boundary`). Their texts are kept unchanged in `references/`, rule numbers included, so earlier references such as "see pm-link-integrity" still point to the right file.

Former agent names that the references still mention (`pm-cross-tab-reconciler`, `pm-md-html-parity-checker`, `pm-cross-dashboard-drift`) are modes of the **pm-report-reviewer** agent since v2.0.0.
