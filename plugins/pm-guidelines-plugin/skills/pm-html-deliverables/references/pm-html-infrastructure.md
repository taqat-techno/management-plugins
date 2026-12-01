> Reference for the **pm-html-deliverables** skill. Until v2.0.0 this was the separate `pm-html-infrastructure` skill; the text below is unchanged.
>
> **When it applies:** HTML infrastructure standards — modular CSS architecture, numbered pipeline scripts, JSON intermediates, folder objective maps, print CSS, embedded content escaping, and Chart.js patterns. Use when building portal infrastructure, CSS architecture, or data pipelines for dashboards.

# HTML Infrastructure Standards

## Zero-Dependency Static HTML (Rule 51)

Every dashboard must be a **self-contained HTML file** that:
- Works offline, on any machine, forever
- Has NO build system, NO bundler, NO server required
- Can be opened by double-clicking the file
- Is suitable for board presentations and long-term archival

## Modular CSS Architecture (Rule 52)

Separate CSS into focused files from day one:

```
static/css/
├── variables.css        # Color tokens, spacing, typography
├── base.css            # Reset, body, global styles
├── layout.css          # Grid, containers, sections
├── nav.css             # Navigation, tabs, sidebar
├── components.css      # Cards, tables, badges, progress bars
├── rtl.css             # Arabic/RTL overrides
└── print.css           # Print-specific styles

```

This allows targeted changes without breaking unrelated pages.

## Pipeline Scripts (Rules 53-54)

### Numbered Execution Order

```
scripts/
├── 01_extract_devops.py       # Pull data from APIs
├── 02_extract_timesheets.py   # Pull timesheet data
├── 03_transform_sprint.py     # Clean and normalize
├── 04_calculate_metrics.py    # Compute KPIs
├── 05_generate_charts.py      # Build chart data
├── 06_build_dashboard.py      # Assemble HTML
└── run_all.sh                 # Execute 01-06 in sequence

```

### JSON Intermediates

Each script reads from and writes to JSON files:

```
data/
├── raw_workitems.json         # Output of 01
├── raw_timesheets.json        # Output of 02
├── normalized_sprint.json     # Output of 03
├── metrics.json               # Output of 04
├── charts.json                # Output of 05
└── dashboard.html             # Output of 06

```

Large JSON intermediates (even 20MB) are worth the storage cost — they decouple pipeline stages so any downstream script can run independently.

## Folder Objective Map (Rule 55)

For projects exceeding 10 subfolders, create `FOLDER_OBJECTIVE_MAP.html`:

```html
<table>
    <tr><th>Folder</th><th>Purpose</th><th>Key Files</th></tr>
    <tr><td>scripts/</td><td>Data pipeline (01-06)</td><td>run_all.sh</td></tr>
    <tr><td>data/</td><td>JSON intermediates</td><td>metrics.json</td></tr>
    <tr><td>templates/</td><td>HTML templates</td><td>dashboard_base.html</td></tr>
</table>

```

New team members can orient themselves immediately.

## Print CSS Protection (Rule 77)

Dashboard print output breaks mid-card without these rules:

```css
@media print {
    .card, .table, .metric-card { break-inside: avoid; }
    h2, h3, h4 { break-after: avoid; }
    .tab-content { display: block !important; } /* Show all tabs */
    .tab-content + .tab-content { break-before: always; }
}

```

Always test `Ctrl+P` after adding print styles. Hidden tabs produce blank pages.

## Embedded Content Escaping

Self-contained HTML with embedded JSON or script data must escape:

| Raw | Escaped |
|-----|---------|
| `</script>` | `<\/script>` |
| Template literal backticks | `\`` |
| `${}` template expressions | `\${}` |

Failure to escape causes the browser to close the `<script>` tag prematurely, breaking the entire page.

## Chart.js Requires `.update()`

When modifying Chart.js chart data programmatically:

```javascript
// BAD: DOM manipulation doesn't work on canvas elements
document.querySelector('canvas').style.display = 'block';

// GOOD: use Chart.js API
myChart.data.datasets[0].data = newData;
myChart.update(); // Required - re-renders the canvas

```

Canvas-based charts are not DOM elements. Always use the chart library's API for updates.

## Infrastructure Checklist

Before delivering any portal or pipeline:

- [ ] CSS is modular (separate files, not one monolith)
- [ ] Pipeline scripts are numbered (01, 02, 03...)
- [ ] JSON intermediates decouple pipeline stages
- [ ] FOLDER_OBJECTIVE_MAP.html exists for projects with 10+ folders
- [ ] Print CSS has `break-inside: avoid` on cards/tables
- [ ] Print CSS shows all tabs with `display: block !important`
- [ ] Embedded content properly escaped (`</script>` to `<\/script>`)
- [ ] Chart.js updates use `.update()` API, not DOM manipulation


---

## v1.8.0 Lesson Absorptions

### Lesson #763 — Phased single-file build patterns

For multi-phase additive builds in a single growing HTML file (e.g., v13 PMO Dashboard's 5 IIFEs across Phases 1-8):

- **One IIFE per phase.** Each starts with `'use strict';`. Self-contained closure prevents cross-phase variable pollution.
- **Console.log signature per phase** (`console.log('[file vN Phase M] ready. Helpers: window.X, window.Y, ...')`) — DevTools console immediately shows which phase IIFEs initialized successfully (signatures present) vs which failed.
- **Expose only public-API helpers via `window.X`.** Phase-specific local helpers stay inside the IIFE.
- **Schema scales via optional fields + scope discriminator.** Add a `scope` field early; never remove old values. Filter logic: `if (e.scope === 'meeting')` — explicit equality check, never negate-check on missing values.
- **Ship continuously when scope is additive-only.** Per-day pause-for-verification adds friction without safety; verify ONCE at end.

### Lesson #764 — Persistent storage patterns for browser-served dashboards

When localStorage's 5MB cap blocks scope:

- **Month-sharded JSON files at `_data/{purpose}/YYYY-MM/{date}.{ext}`.** localStorage stays as fast read cache; file write is the durable record. Server endpoint creates monthDir on demand.
- **`Storage.prototype.setItem` patch with key filter** (NEVER global). Patch ONCE per IIFE: preserve original via `var origSetItem = Storage.prototype.setItem`. Filter by specific key. Debounce side-effect 1500ms so rapid sequential writes coalesce. Make non-blocking — call original first, then setTimeout the side-effect.
- **JSON wrapper schema:** include schema version + savedAt + entryCount + entries fields. Server creates monthDir on every write — idempotent.

Reference: `D:\Global Lessons\global_lessons.md` lessons #763, #764.