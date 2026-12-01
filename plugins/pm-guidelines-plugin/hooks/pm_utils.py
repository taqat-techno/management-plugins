"""Shared utilities for PM Guidelines hooks."""

import os
from pathlib import Path

# Directories where PM deliverables live (hooks fire on these)
PM_DIRECTORIES = [
    'researches',
    'tasks',
    'reports',
    'deliverables',
    'dashboards',
    'proposals',
    'presentations',
]

# Broader parent directory patterns (checked case-insensitively against full path)
PM_PARENT_PATTERNS = [
    'project management',
    'khairgate',
    'deliverable',
    'weekly meeting',
    'monthly report',
    'outlook',
]

# Filename keywords that indicate a PM deliverable
PM_FILENAME_KEYWORDS = [
    'dashboard', 'report', 'agenda', 'analysis',
    'proposal', 'presentation', 'okr', 'kpi',
    'meeting', 'status', 'backlog', 'milestone',
    'variance', 'risk_register', 'stakeholder',
]

# File extensions for PM deliverables
PM_EXTENSIONS = {'.html', '.md', '.htm'}


def is_pm_deliverable(file_path):
    """Check if a file is in a PM deliverable directory or matches PM filename patterns."""
    if not file_path:
        return False

    normalized = file_path.replace('\\', '/').lower()

    # Check extension first (gate)
    ext = os.path.splitext(normalized)[1]
    if ext not in PM_EXTENSIONS:
        return False

    # Check if any PM directory is in the path (original logic)
    parts = normalized.split('/')
    for part in parts:
        if part in PM_DIRECTORIES:
            return True

    # Fallback 1: Check if a parent directory matches broader patterns
    for pattern in PM_PARENT_PATTERNS:
        if pattern in normalized:
            return True

    # Fallback 2: Check if filename contains PM deliverable keywords
    filename = parts[-1] if parts else ''
    filename_no_ext = os.path.splitext(filename)[0]
    for keyword in PM_FILENAME_KEYWORDS:
        if keyword in filename_no_ext:
            return True

    return False


def is_html_file(file_path):
    """Check if file is an HTML file."""
    if not file_path:
        return False
    ext = os.path.splitext(file_path)[1].lower()
    return ext in {'.html', '.htm'}


def is_powershell_file(file_path):
    """Check if file is a PowerShell script."""
    if not file_path:
        return False
    ext = os.path.splitext(file_path)[1].lower()
    return ext in {'.ps1', '.psm1', '.psd1'}


def is_dashboard_file(file_path):
    """Check if file appears to be a dashboard or report HTML."""
    if not is_html_file(file_path):
        return False

    normalized = file_path.replace('\\', '/').lower()
    dashboard_keywords = ['dashboard', 'report', 'kpi', 'okr', 'metrics', 'analytics']
    return any(kw in normalized for kw in dashboard_keywords)


def hook_output(event, deny_reason=None, context=None):
    """Build the hook JSON that Claude Code actually reads (hooks reference, Nov 2026).

    - PreToolUse block: hookSpecificOutput.permissionDecision "deny" + permissionDecisionReason
      (the reason is shown to Claude). Exit code stays 0.
    - Advisory text (PreToolUse or PostToolUse): hookSpecificOutput.additionalContext.
    Returns None when there is nothing to say. A top-level "description" field is NOT read
    by Claude Code; v1.x hooks used it, so their advice never reached the model.
    """
    if not deny_reason and not context:
        return None
    out = {"hookEventName": event}
    if deny_reason and event == 'PreToolUse':
        out["permissionDecision"] = "deny"
        out["permissionDecisionReason"] = deny_reason
    if context:
        out["additionalContext"] = context
    return {"hookSpecificOutput": out}


def emit(event, deny_reason=None, context=None):
    """Print the hook JSON (if any) to stdout. Callers then exit 0."""
    import json
    import sys
    payload = hook_output(event, deny_reason, context)
    if payload:
        sys.stdout.write(json.dumps(payload))


def read_file_safe(file_path, max_size=500_000):
    """Safely read a file, returning empty string on failure."""
    try:
        path = Path(file_path)
        if not path.exists():
            return ''
        if path.stat().st_size > max_size:
            return ''
        return path.read_text(encoding='utf-8', errors='replace')
    except (IOError, OSError):
        return ''
