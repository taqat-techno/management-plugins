---
name: pm-report-evidence
description: >-
  Quality and evidence rules for PM deliverables: status reports, proposals, board decks, email drafts and any table-based report. Covers specific wording, self-explanatory cells and labels, the 3-version email pattern, a named source for every load-bearing number, name, date or status, a live data-readiness check before quoting sprint counts, totals, costs or KPIs, verifying subagent or search-agent claims before reusing them, and Azure DevOps data patterns (real states, one WIQL query per type, the Blocked field). Use when writing or reviewing a report, quoting live project data, or passing on another agent's findings.
license: "MIT"
metadata:
  version: "2.0.0"
  model: sonnet
---

# PM report evidence

Read the reference that matches the task before you act; when several match, read each. Full path of each: `${CLAUDE_SKILL_DIR}/references/<file>`.

| When you are... | Read |
|---|---|
| Writing or reviewing a report, proposal, board deck or email draft | [`references/pm-report-writing.md`](references/pm-report-writing.md) |
| Putting any number, name, date, count, status or owner into a deliverable | [`references/pm-source-provenance.md`](references/pm-source-provenance.md) |
| Quoting live project data (sprint counts, open tasks, users, costs, licences) | [`references/pm-data-readiness.md`](references/pm-data-readiness.md) |
| Reusing a claim from a subagent, search agent, workflow result or earlier session | [`references/pm-subagent-verification.md`](references/pm-subagent-verification.md) |
| Building a view or query on Azure DevOps data (states, WIQL, Blocked field, roster) | [`references/pm-devops-integration.md`](references/pm-devops-integration.md) |

Since v2.0.0 this skill merges 5 former skills (`pm-report-writing`, `pm-source-provenance`, `pm-data-readiness`, `pm-subagent-verification`, `pm-devops-integration`). Their texts are kept unchanged in `references/`, rule numbers included, so earlier references such as "see pm-link-integrity" still point to the right file.
