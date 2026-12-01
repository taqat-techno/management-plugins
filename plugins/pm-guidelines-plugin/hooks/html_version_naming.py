#!/usr/bin/env python3
"""HTML Version Naming — Tier 2 Quality Hook (PreToolUse)

Before writing a deliverable file, checks if the filename uses
version suffixes (_v2, _v3) when a previous version already exists.

Advisory only: returns hookSpecificOutput.additionalContext (v2.0.0). Exit code is always 0.
"""

import json
import os
import re
import sys
from pathlib import Path

PLUGIN_ROOT = os.environ.get('CLAUDE_PLUGIN_ROOT', os.path.dirname(__file__))
if PLUGIN_ROOT not in sys.path:
    sys.path.insert(0, os.path.join(PLUGIN_ROOT, 'hooks'))

try:
    from pm_utils import is_pm_deliverable
except ImportError:
    def is_pm_deliverable(p):
        return os.path.splitext(p)[1].lower() in {'.html', '.htm', '.md'}


def check(input_data):
    """Return ('context', advice) when a Write overwrites an unversioned PM deliverable, else None."""
    if input_data.get('tool_name', 'Write') != 'Write':
        return None
    tool_input = input_data.get('tool_input', {}) or {}
    file_path = tool_input.get('file_path', '')

    if not is_pm_deliverable(file_path):
        return None

    path = Path(file_path)
    stem = path.stem
    ext = path.suffix

    # Already has version suffix — fine
    if re.search(r'_v\d+$', stem):
        return None

    # Check if file already exists (overwrite without versioning)
    if not path.exists():
        return None

    # File exists and new write has no version suffix — warn
    # Find existing versions
    parent = path.parent
    existing_versions = sorted(parent.glob(f'{stem}_v*{ext}'))
    if existing_versions:
        latest = existing_versions[-1].stem
        latest_num = re.search(r'_v(\d+)$', latest)
        next_num = int(latest_num.group(1)) + 1 if latest_num else 2
    else:
        next_num = 2

    suggestion = f'{stem}_v{next_num}{ext}'
    return ('context', f"[pm-guidelines] Overwriting '{path.name}' without version suffix.\n\n"
                       f"Suggestion: use '{suggestion}' to preserve version history.\n"
                       f"Keep old versions in versioned folders (v1/, v2/) for audit trails.")


def main():
    """Standalone entry point (the registered hook is pre_write_dispatcher.py since v2.0.0)."""
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError) as e:
        print(f"pm-guidelines:html_version_naming: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(0)
    result = check(input_data)
    if result:
        from pm_utils import emit
        emit('PreToolUse', context=result[1])
    sys.exit(0)


if __name__ == '__main__':
    main()
