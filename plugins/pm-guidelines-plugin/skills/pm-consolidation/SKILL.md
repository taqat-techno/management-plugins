---
name: pm-consolidation
description: >-
  Consolidating several analyses or files: conflict tracking with numbered IDs, colour-coded source attribution, 3-tier gap classification, and recommendations kept as recommendations; plus the coverage-matrix discipline before creating a new file, offering a 'create a new file' option, or deleting an orphan (80% or more overlap means enhance the existing file). Use when merging analyses, or before creating, proposing or deleting a deliverable file.
license: "MIT"
metadata:
  version: "2.0.0"
  model: opus
---

# PM consolidation

Read the reference that matches the task before you act; when several match, read each. Full path of each: `${CLAUDE_SKILL_DIR}/references/<file>`.

| When you are... | Read |
|---|---|
| Merging two or more independent analyses into one output | [`references/pm-consolidation.md`](references/pm-consolidation.md) |
| About to create a new file, offer "create new file" as an option, or delete an orphan | [`references/pm-coverage-matrix.md`](references/pm-coverage-matrix.md) |

Since v2.0.0 this skill merges 2 former skills (`pm-consolidation`, `pm-coverage-matrix`). Their texts are kept unchanged in `references/`, rule numbers included, so earlier references such as "see pm-link-integrity" still point to the right file.
