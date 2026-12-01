#!/usr/bin/env python3
"""Pre-Write Dispatcher — Unified PreToolUse hook (v2.0.0)

Runs the plugin's four PreToolUse checks in ONE process instead of four:
- pat_token_guard         Write | Edit | MultiEdit | Bash   (block: secret in content/command)
- source_file_protection  Write | Edit | MultiEdit          (block: FROZEN or protected path)
- electron_renderer_check Write | Edit | MultiEdit          (block: #746a/b; warn: #746c)
- html_version_naming     Write                             (warn: unversioned overwrite)

Why one process: on Windows every hook command is a chain of 3-4 processes (Git Bash wrapper,
bash, py launcher, python). One Edit fired four separate guard chains, and when the machine ran
low on commit memory the chains failed to start and the guards failed open (global lesson #2656).

Output: hookSpecificOutput with permissionDecision "deny" + permissionDecisionReason for a block
(the reason is shown to Claude), or additionalContext for warnings. Exit code is always 0.
A check that raises is logged to stderr and skipped; the other checks still run.
"""

import json
import os
import sys

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
if HOOKS_DIR not in sys.path:
    sys.path.insert(0, HOOKS_DIR)

from pm_utils import emit  # noqa: E402
import pat_token_guard  # noqa: E402
import source_file_protection  # noqa: E402
import electron_renderer_check  # noqa: E402
import html_version_naming  # noqa: E402

# (module, tools it applies to). Order matters: the first "deny" wins, so the secret guard runs first.
CHECKS = [
    (pat_token_guard, {'Write', 'Edit', 'MultiEdit', 'Bash'}),
    (source_file_protection, {'Write', 'Edit', 'MultiEdit'}),
    (electron_renderer_check, {'Write', 'Edit', 'MultiEdit'}),
    (html_version_naming, {'Write'}),
]


def run_checks(input_data):
    """Return (deny_reason or None, [context strings])."""
    tool_name = input_data.get('tool_name', '')
    contexts = []
    for module, tools in CHECKS:
        if tool_name not in tools:
            continue
        try:
            result = module.check(input_data)
        except Exception as e:  # one broken check must not disable the others
            print(f"pm-guidelines:pre_write_dispatcher: {module.__name__}: {type(e).__name__}: {e}",
                  file=sys.stderr)
            continue
        if not result:
            continue
        kind, text = result
        if kind == 'deny':
            return text, contexts
        contexts.append(text)
    return None, contexts


def main():
    try:
        input_data = json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
    except Exception as e:
        print(f"pm-guidelines:pre_write_dispatcher: bad input: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(0)
    deny_reason, contexts = run_checks(input_data)
    emit('PreToolUse', deny_reason=deny_reason, context='\n\n'.join(contexts) if contexts else None)
    sys.exit(0)


if __name__ == '__main__':
    main()
