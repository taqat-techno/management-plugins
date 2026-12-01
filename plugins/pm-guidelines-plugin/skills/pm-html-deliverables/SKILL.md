---
name: pm-html-deliverables
description: >-
  Standards for HTML dashboards and PM web deliverables: OKR/KPI dashboard design (auto-scoring, source tab, fetch-time stamps, drill-downs, modals), static-HTML infrastructure (modular CSS, pipeline scripts, print CSS, Chart.js), cloning a versioned HTML file to the next version without leaking old state, keeping links intact when moving or renaming files, and keeping totals identical across the tabs of a multi-tab dashboard. Use when creating, editing, cloning, moving or reviewing dashboard or report HTML.
license: "MIT"
metadata:
  version: "2.0.0"
  model: sonnet
---

# PM HTML deliverables

Read the reference that matches the task before you act; when several match, read each. Full path of each: `${CLAUDE_SKILL_DIR}/references/<file>`.

| When you are... | Read |
|---|---|
| Designing or editing an OKR, KPI, PMO or sprint dashboard | [`references/pm-dashboard-design.md`](references/pm-dashboard-design.md) |
| CSS architecture, pipeline scripts, print CSS, embedded content, Chart.js | [`references/pm-html-infrastructure.md`](references/pm-html-infrastructure.md) |
| Cloning v[N-1] of an HTML deliverable into v[N] | [`references/pm-multi-version-clone.md`](references/pm-multi-version-clone.md) |
| Moving, renaming or reorganising deliverable files or folders | [`references/pm-link-integrity.md`](references/pm-link-integrity.md) |
| A dashboard where the same total appears on more than one tab | [`references/pm-cross-tab-reconciler.md`](references/pm-cross-tab-reconciler.md) |

Since v2.0.0 this skill merges 5 former skills (`pm-dashboard-design`, `pm-html-infrastructure`, `pm-multi-version-clone`, `pm-link-integrity`, `pm-cross-tab-reconciler`). Their texts are kept unchanged in `references/`, rule numbers included, so earlier references such as "see pm-link-integrity" still point to the right file.

Former agent names that the references still mention (`pm-cross-tab-reconciler`, `pm-md-html-parity-checker`, `pm-cross-dashboard-drift`) are modes of the **pm-report-reviewer** agent since v2.0.0.
