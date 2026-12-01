# PM Guidelines Plugin for Claude Code

> Cross-project PM best practices for Claude Code: report and evidence quality, HTML dashboards, bilingual EN/AR documents, estimation, consolidation, sprint-governance reports and global-lessons upkeep.

**v2.0.0** | 9 skills (loaded on demand) | 2 hook processes | 5 read-only agents (+3 reviewer modes) | 2 slash commands

---

## What changed in 2.0.0

v2.0.0 makes the plugin's existing knowledge reach Claude. Three defects in v1.x meant most of it never did:

1. **17 of 19 skills could not be discovered.** Claude Code finds plugin skills only under `skills/<name>/SKILL.md` (or folders listed under a `skills` key in `plugin.json`). v1.x kept them in root-level folders, so only the two copied into `skills/` by hand were ever listed. All skills now live under `skills/`.
2. **Advisory hook findings never reached Claude.** v1.x hooks printed a top-level `"description"` field, which Claude Code does not read. Findings now go through `hookSpecificOutput.additionalContext`, and blocks through `permissionDecision: "deny"` with a reason Claude can see.
3. **Specialist delegation could not run.** `pm-report-reviewer` told Claude to launch other agents, but a subagent cannot start another subagent. The three specialists are now modes the reviewer runs itself.

It also cuts hook processes per file edit from up to 6 to 2. On Windows each hook command is a chain of 3–4 processes, and under memory pressure the chains failed to start, so the guards failed open.

### Migration: old names to new

| v1.x | v2.0.0 |
|---|---|
| Skills `pm-report-writing`, `pm-source-provenance`, `pm-data-readiness`, `pm-subagent-verification`, `pm-devops-integration` | Skill **`pm-report-evidence`** (each old text kept unchanged in `references/`) |
| Skills `pm-dashboard-design`, `pm-html-infrastructure`, `pm-multi-version-clone`, `pm-link-integrity`, `pm-cross-tab-reconciler` | Skill **`pm-html-deliverables`** |
| Skills `pm-session-discipline`, `pm-context-boundary` | Skill **`pm-session-discipline`** |
| Skills `pm-consolidation`, `pm-coverage-matrix` | Skill **`pm-consolidation`** |
| Skills `pm-bilingual-standards`, `pm-estimation`, `sprint-insights`, `pm-standalone-updater`, `lesson-sync` | Same names, moved under `skills/` (descriptions shortened; bodies unchanged) |
| Agents `pm-cross-tab-reconciler`, `pm-md-html-parity-checker`, `pm-cross-dashboard-drift` | Modes of **`pm-report-reviewer`** (`reviewer-modes/`, instructions unchanged) |
| Hooks `pat_token_guard`, `source_file_protection`, `electron_renderer_check`, `html_version_naming` (4 processes) | **`pre_write_dispatcher.py`** (1 process; the modules keep their logic and a `check()` function) |
| Hooks `post_write_dispatcher` + `version_drift_detector` (2 processes) | **`post_write_dispatcher.py`** (1 process) |
| Hooks `session_end_lessons` (Stop, every turn), `search_index_rebuild`, `git_pull_before_analysis` (every Read) | Retired |
| 7 single-check scripts already replaced by the dispatcher in v1.x (`status_label_enforcer.py` and others) | Removed (their logic lives in `post_write_dispatcher.py`) |

Anything that named an old skill or agent should use the new name. The reference files keep their old names, so text such as "see pm-link-integrity" still points to the right file.

---

## What It Does

| Layer | Purpose | How it works |
|-------|---------|-------------|
| **Skills** (9) | Authoring guidance | Listed by name and short description; the full text loads only when a task matches. Merged skills are routers: a short table points to the reference file for the task. |
| **Hooks** (2 processes) | Real-time guards and checks | `pre_write_dispatcher` on Write/Edit/MultiEdit/Bash; `post_write_dispatcher` on Write/Edit/MultiEdit. Advisory checks are scoped to PM deliverables. |
| **Agents** (5) | Read-only review before delivery | `pm-report-reviewer` (with 3 modes), `pm-bilingual-qa`, `pm-link-auditor`, `lesson-gap-analyzer`, `pm-lessons-content-duplicates` |
| **Slash commands** (2) | `global_lessons.md` maintenance | `/pm-guidelines:PM-lessons-audit`, `/pm-guidelines:PM-lessons-refine` |

---

## Skills (9)

| Skill | Use when | References |
|---|---|---|
| `pm-report-evidence` | Writing or reviewing a report, proposal, board deck or email; quoting live data; reusing another agent's findings | pm-report-writing, pm-source-provenance, pm-data-readiness, pm-subagent-verification, pm-devops-integration |
| `pm-html-deliverables` | Creating, editing, cloning, moving or reviewing dashboard or report HTML | pm-dashboard-design, pm-html-infrastructure, pm-multi-version-clone, pm-link-integrity, pm-cross-tab-reconciler |
| `pm-session-discipline` | Session state, lesson capture, git pull; a deliverable leaving the team | pm-session-discipline, pm-context-boundary |
| `pm-consolidation` | Merging analyses; before creating, proposing or deleting a file | pm-consolidation, pm-coverage-matrix |
| `pm-bilingual-standards` | EN/AR documents, RTL, paired spans, i18n commits | — |
| `pm-estimation` | Story points, person-months, AI multipliers, variance tables | — |
| `sprint-insights` | Sprint governance reports for an Azure DevOps project | — |
| `pm-standalone-updater` | Enhanced standalone versions, kickoff packages, Document Control | — |
| `lesson-sync` | Routing lessons in `global_lessons.md` to plugin components | — |

---

## Hooks (2 processes)

| Process | Event | Checks |
|---|---|---|
| `pre_write_dispatcher.py` | PreToolUse: Write, Edit, MultiEdit, Bash | **Block:** secrets in content or commands (GitHub, AWS, npm, `sk-`, Bearer, Azure DevOps PAT with context; now also MultiEdit) · FROZEN paths (`.pm-frozen-paths`, lesson #750) · protected source analyses (`.pm-protected-paths`) · Electron renderer `window.prompt/alert/confirm` and renderer `fetch()` to localhost (#746a/b). **Warn:** new `ipcMain.handle` in main-process code (#746c) · overwriting an unversioned PM deliverable |
| `post_write_dispatcher.py` | PostToolUse: Write, Edit, MultiEdit | **Advise:** status labels · title consistency · HTML render reminder · bilingual parity and numeric mirror · nested anchor in card (#774a) · dashboard source tab and timestamps · modal accessibility · print CSS · PowerShell 5.1 dialect · Document Control version drift in standalone/kickoff folders |

Both processes always exit 0. A block is `hookSpecificOutput.permissionDecision: "deny"` with `permissionDecisionReason` (shown to Claude); advice is `hookSpecificOutput.additionalContext`. A check that raises is logged to stderr and skipped while the others still run. Timeouts are 20 s.

---

## Agents (5)

| Agent | Skills preloaded | Purpose |
|---|---|---|
| `pm-report-reviewer` | pm-report-evidence, pm-html-deliverables, pm-bilingual-standards, pm-session-discipline | Reviews a finished deliverable and returns a scored verdict. Modes (in `reviewer-modes/`): **cross-tab reconciliation** for multi-tab dashboards, **source parity** for MD/HTML siblings, **cross-dashboard drift** (stale version links, localhost port drift, timestamp parsing; `/PM-cross-ref-audit`) |
| `pm-bilingual-qa` | pm-bilingual-standards | Structural validation of bilingual EN/AR HTML |
| `pm-link-auditor` | pm-html-deliverables | Post-hoc hyperlink integrity audit of a folder or file |
| `lesson-gap-analyzer` | lesson-sync | Coverage of `global_lessons.md` across plugin components |
| `pm-lessons-content-duplicates` | lesson-sync | Same-topic lessons filed under different numbers |

All agents are read-only (Read, Grep, Glob).

---

## Slash Commands (2 — new in v1.8.0)

| Command | Purpose |
|---------|---------|
| `/pm-guidelines:PM-lessons-audit` | Read-only structural audit of `global_lessons.md` — collisions, single-lesson categories, empty categories, out-of-order date blocks, max number, total counts. Uses deterministic shell primitives only (no eyeball enumeration). Output feeds Section A/C/D of the refinement decision sheet. |
| `/pm-guidelines:PM-lessons-refine` | Orchestrates the 7-step refinement pass: pre-flight HEAD snapshot → structural audit (above) + semantic dupe agent → decision sheet → mechanical renumber → judgment merges → category absorptions → verify → PR. Dogfoods Rule 38-bis (reflog-aware mid-session verification) throughout. Supports `--dry-run`, `--section-a-only`, `--focus=N`, `--no-pr` flags. |

Both commands are read-only by default; the orchestrator only edits files after the user marks the decision sheet with explicit ✅/❌/✏️ per row.

---

---

## Configuration

### Protected Source Files

Create a `.pm-protected-paths` file in your project root to block edits to source analysis files:

```
# One glob pattern per line
**/S1/*
**/S2/*
**/source-analysis/*

```

The `source_file_protection` hook reads this file and blocks any Write/Edit to matching paths. If no config file exists, the hook is a no-op.

### PM Directories

Hooks only fire on files in these directories:

- `researches/`
- `reports/`
- `deliverables/`
- `dashboards/`
- `proposals/`
- `presentations/`
- `tasks/`

Files outside these directories are never checked.

---

---

## Plugin Structure

```
pm-guidelines-plugin/
├── .claude-plugin/plugin.json
├── skills/
│   ├── pm-report-evidence/      SKILL.md + references/ (5)
│   ├── pm-html-deliverables/    SKILL.md + references/ (5)
│   ├── pm-session-discipline/   SKILL.md + references/ (2)
│   ├── pm-consolidation/        SKILL.md + references/ (2)
│   ├── pm-bilingual-standards/  SKILL.md
│   ├── pm-estimation/           SKILL.md
│   ├── sprint-insights/         SKILL.md
│   ├── pm-standalone-updater/   SKILL.md
│   └── lesson-sync/             SKILL.md
├── agents/                      5 agents
├── reviewer-modes/              3 modes of pm-report-reviewer
├── commands/                    PM-lessons-audit.md, PM-lessons-refine.md
├── hooks/
│   ├── hooks.json               2 registrations
│   ├── pre_write_dispatcher.py  runs the 4 modules below
│   ├── pat_token_guard.py, source_file_protection.py, electron_renderer_check.py, html_version_naming.py
│   ├── post_write_dispatcher.py (imports version_drift_detector.py)
│   ├── pm_utils.py              shared helpers + hook_output()/emit()
│   └── health_check.py
├── sem/COUNTING.md
└── tests/
```

---

## Guidelines Covered

The 137 guidelines are organized into domains:

| Domain | Guidelines | Components |
|--------|-----------|------------|
| Report Writing | 1-4 | pm-report-writing skill, post_write_dispatcher hook |
| Status Labels | 5-7 | pm-report-writing skill, post_write_dispatcher hook |
| Bilingual EN/AR | 8-10, 33 | pm-bilingual-standards skill, post_write_dispatcher hook |
| Email Drafting | 11-13 | pm-report-writing skill |
| HTML Deliverables | 14-15 | pre_write_dispatcher (version-naming check), post_write_dispatcher hook |
| Data Validation | 16-18 | pm-estimation skill |
| OKR/KPI Dashboards | 19-21 | pm-dashboard-design skill, post_write_dispatcher hook |
| Search Index | 22-23 | search-index note (hook retired in v2.0.0) |
| Project Estimation | 24-27 | pm-estimation skill |
| DevOps Integration | 28-35 | pm-devops-integration skill, pat_token_guard hook |
| Session Workflow & Git | 36-39 | pm-session-discipline skill, git pull rule in the pm-session-discipline skill (hook retired in v2.0.0) |
| Data Analysis | 40-43 | pm-estimation skill |
| Memory & Lessons | 44-46 | pm-session-discipline skill, session-close step (Stop hook retired in v2.0.0) |
| Consolidation | 47-50 | pm-consolidation skill, source_file_protection hook |
| Portal Architecture | 51-56 | pm-html-infrastructure skill |
| Dashboard Maintenance | 57-60 | pm-dashboard-design skill |
| Standalone Updater | 61-74 | pm-standalone-updater skill, post_write_dispatcher (version-drift check) |
| OKR Dashboard v2 | 75-83 | pm-dashboard-design skill |
| Auto-Updater & UX | 84-89 | pm-standalone-updater skill |
| Cross-File Consistency | 90-99 | pm-session-discipline skill |
| Git & Deployment | 100-109 | pm-session-discipline skill |
| Dashboard & KPI Design | 110-114 | pm-dashboard-design skill |
| Document Consolidation | 115-116 | pm-consolidation skill |
| Modal, Audit & i18n | 117-120 | pm-dashboard-design skill |
| OKR Dashboard v3 | 121-133 | pm-dashboard-design skill |
| Email Analysis | 134-137 | pm-report-writing skill |
| Cross-Tab Reconciliation (v1.5) | CT-01..CT-05 + ~71 lessons on dashboard number drift | pm-cross-tab-reconciler skill |
| File Movement & Link Integrity (v1.5) | LI-01..LI-06 + ~38 lessons on move-breakage | pm-link-integrity skill |
| Context Boundary / External Delivery (v1.5) | CB-01..CB-07 + ~20 lessons on leakage | pm-context-boundary skill |
| Localstorage Schema Versioning (v1.5) | Rule 114-bis | pm-dashboard-design skill |
| Canonical Roster + Data Readiness Gate (v1.5) | Rule DR-1 | pm-devops-integration + pm-estimation skills |
| End-of-Session Repo Discipline + MD-is-Source (v1.5) | Rule 36-bis + HTML-MD-01 | pm-session-discipline skill |
| Project-Context Boundary in Reports (v1.5) | Rule 94-bis | pm-report-writing skill |
| Deep Body-Text Audit for Standalones (v1.5) | Rule 57-bis | pm-standalone-updater skill |
| Rubric Expansion — Roster Drift, Cross-Project Leak, Unquantified Adjectives, Risk/Action Owners (v1.6) | RQ-11..RQ-17 + score caps | pm-report-reviewer agent |
| Cross-Tab Numeric Audit (v1.6) | CR-01..CR-11 | pm-cross-tab-reconciler agent |
| MD↔HTML Semantic Parity (v1.6) | PA-01..PA-15 | pm-report-reviewer (source-parity mode) |
| Data-Readiness Gate Workflow (v1.7) | DR-A..DR-E + Rule DR-1 | pm-data-readiness skill |
| Post-Hoc Link Integrity Audit (v1.7) | LA-01..LA-12 | pm-link-auditor agent |

---

---

## Health Check

Validate plugin integrity with a single command:

```bash
py hooks/health_check.py

```

Checks: hooks.json file references, agent skill references, orphaned files, lesson count vs plugin.json, skill directories, plugin metadata, model declarations.

---

---

## Testing

```bash
py -m pytest tests/ -v                                        # full suite (pytest)
py -m unittest discover -s tests -p "test_hooks_v2.py" -v     # v2 hook tests, stdlib only
```

| Test file | Coverage |
|---|---|
| `test_hooks_v2.py` | v2.0.0 output contract (no `"description"` field in any registered hook), pre-dispatcher blocks and warnings with planted bad and clean cases, end-to-end stdin runs of both dispatchers, version drift, failure isolation |
| `test_pm_utils.py` | Path matching, file type detection, safe reading |
| `test_pat_token_guard.py` | Secret detection (GitHub, AWS, Azure, npm, Bearer) |
| `test_post_write_dispatcher.py` | The consolidated post-write checks and graceful degradation |

---

## Version History

**v1.5.0 added three skills-first authoring surfaces** — `pm-cross-tab-reconciler` (single-source-of-truth for multi-tab dashboards), `pm-link-integrity` (catalogue-before-move workflow for file reorganizations), and `pm-context-boundary` (internal-term scrub before external delivery). No new hooks; authoring-time guidance prevents mistakes the dispatcher would otherwise only flag after the Write lands.

**v1.6.0 added two read-only audit agents** — `pm-cross-tab-reconciler` (audit side of the skill; reads a finished dashboard and reports numeric drift) and `pm-md-html-parity-checker` (diagnoses which side of an MD↔HTML sibling pair is stale). `pm-report-reviewer` gained 7 new rubric rules (RQ-11..RQ-17 covering roster drift, cross-project leakage, unquantified adjectives, missing owners/due-dates), two score caps (risk/action owners → max 79; cross-project leakage → auto-downgrade to NEEDS REVISION), and auto-delegation to the two new specialist agents when applicable.

**v1.7.0 adds the final two optional Phase-3 surfaces** — `pm-data-readiness` skill (probe-before-publish workflow: every live-data claim gets a fresh probe, provenance record, and explicit confidence level; degrades honestly to LOW CONFIDENCE when probes fail) and `pm-link-auditor` agent (post-hoc hyperlink integrity audit; companion to the pm-link-integrity skill for files that were moved outside the skill's workflow). With this release the plugin covers all 12 failure gaps identified in the skills-first plan.

**v1.8.0 adds the lesson-refinement workflow toolchain** — captures the manual May 7 refinement pass on `global_lessons.md` as reusable plugin components: `/pm-guidelines:PM-lessons-audit` slash command (deterministic structural audit using the same primitives baked into `lesson-gap-analyzer`), `pm-lessons-content-duplicates` agent (semantic dupe detector — same-topic lessons under different numbers, replaces general-purpose subagent invocation), and `/pm-guidelines:PM-lessons-refine` orchestrator (chains audit + decision sheet + renumber + merge + verify + PR — turns a 2-hour manual pass into ~30 min of orchestration). Also includes the `lesson-gap-analyzer` deterministic-primitives fix (the May 7 audit miss: reported 18 collisions when there were 23) and Rule 38-bis (reflog-aware mid-session verification) added to `pm-session-discipline`, both shipped earlier today via PR #1.

**v1.9.0 adds the `sprint-insights` skill** — the Sprint Governance & Reporting workflow for an Azure DevOps project: derive + **CONFIRM** the project-named deliverables folder, set it up (or reconcile a mis-named/mis-located one), then produce the bilingual EN/AR sprint-governance deliverable set (sprint report, governance validation, gap-closure verification, executive board brief, success-criteria scorecard, operational action plan) from a **LIVE read-only** ADO pull. Pairs with the `/sprint-insights` slash command and the `feedback-sprint-insights-request-workflow` memory rule.

**v1.10.0 plugin.json description (kept for the record):** Cross-project PM best practices enforcement — 691 guidelines, 17 skills, 2 slash commands, 7 agents, 9 hooks (7 quality checks in single dispatcher + 2 PreToolUse guards). v1.10.0 hardens the sprint-insights skill on report verifiability: rule 12 now requires BOTH operands of in-sprint % and eventual % to be published as their own table columns (Planned @close / Completed @close / In-sprint % then Items now / Completed now / Eventual %) under a two-tier header separating at-close (immutable, ASOF) from today (live membership, no ASOF) — labelling the denominator in a callout proved insufficient, because a reader can only test a percentage against numbers on its own row; and new rule 14 requires every data-table column to carry a bilingual ? tooltip with its exact definition and the query behind it. Origin: the KhairGate BMS & Wallet Jul-19 board report printed Eventual % with neither numerator nor denominator anywhere in the document, so 92% (really 144/156) read as broken against the printed Planned 177 / Completed 114, and Sprint 6-BMS showed 22% < 27% — impossible on a shared denominator. Global lessons #1291 (amended), #1332, #1333. v1.9.0 adds the sprint-insights skill — the Sprint Governance & Reporting workflow for an Azure DevOps project (derive + CONFIRM the project-named deliverables folder, set it up or reconcile a mis-named one, then produce the bilingual EN/AR sprint-governance deliverable set — sprint report, governance validation, gap-closure, executive brief, success-criteria scorecard, operational action plan — from a LIVE read-only ADO pull; pairs with the /sprint-insights slash command and the feedback-sprint-insights-request-workflow memory rule). v1.8.0 adds Tier 1 operationalization of lessons #746-#776: frozen-artifact guard (extends source_file_protection with .pm-frozen-paths config — blocks edits to FROZEN HTML files like PMO Dashboard v10/v11/v12/v13/v14 + STP v3-v8); electron_renderer_check PreToolUse hook (blocks window.prompt/alert/confirm + renderer-side localhost fetch in Electron renderer files; warns on new ipcMain.handle); pm-multi-version-clone skill (3-rule v[N-1]→v[N] HTML clone hygiene); pm-cross-dashboard-drift agent (audits stale jump-list hrefs + localhost port drift + new Date(+'Z') NaN traps); pm-coverage-matrix skill (3-rule discipline: matrix-before-create, AskUserQuestion-options, delete-with-migration). v1.8.0 also adds the lesson-refinement workflow toolchain — the /pm-guidelines:PM-lessons-audit slash command (deterministic structural audit of global_lessons.md), the pm-lessons-content-duplicates agent (semantic dupe detector), and the /pm-guidelines:PM-lessons-refine orchestrator (chains audit + decision sheet + renumber + merge + verify + PR), plus the lesson-gap-analyzer deterministic-primitives fix (PR #1) and Rule 38-bis (reflog-aware mid-session verification) in pm-session-discipline. Earlier versions: v1.7.0 added pm-data-readiness skill + pm-link-auditor agent.

---

## License

MIT - TaqaTechno
