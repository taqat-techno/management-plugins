"""v2.0.0 hook tests (stdlib unittest; also collected by pytest).

Every check has a planted bad case that must trip and a clean case that must pass
(global lesson #2877: a guard is only trusted once it has failed on purpose), plus
end-to-end runs that feed JSON on stdin exactly as Claude Code does.

Run:  py -m unittest discover -s tests -p "test_hooks_v2.py"
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS_DIR = os.path.join(PLUGIN_ROOT, 'hooks')
if HOOKS_DIR not in sys.path:
    sys.path.insert(0, HOOKS_DIR)
os.environ.setdefault('CLAUDE_PLUGIN_ROOT', PLUGIN_ROOT)

import pre_write_dispatcher as pre  # noqa: E402
import pm_utils  # noqa: E402

# Built at runtime so this file itself never contains a token-shaped literal.
FAKE_GH_TOKEN = 'gh' + 'p_' + 'A1b2' * 9
NESTED_CARD_HTML = '<div><a class="card" href="#a"><span>x</span><a href="#b">inner</a></a></div>\n'


def _read(path):
    with open(path, encoding='utf-8') as fh:
        return fh.read()


def run_hook(script, payload, cwd=None):
    """Run a hook script like Claude Code does: JSON on stdin, read stdout, expect exit 0."""
    proc = subprocess.run(
        [sys.executable, os.path.join(HOOKS_DIR, script)],
        input=json.dumps(payload).encode('utf-8'),
        capture_output=True, cwd=cwd, timeout=60,
    )
    out = proc.stdout.decode('utf-8').strip()
    return proc.returncode, (json.loads(out) if out else None), proc.stderr.decode('utf-8', 'replace')


class TestOutputContract(unittest.TestCase):
    def test_deny_shape(self):
        o = pm_utils.hook_output('PreToolUse', deny_reason='no')
        self.assertEqual(o['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertEqual(o['hookSpecificOutput']['permissionDecisionReason'], 'no')
        self.assertEqual(o['hookSpecificOutput']['hookEventName'], 'PreToolUse')
        self.assertNotIn('description', o)

    def test_context_shape(self):
        o = pm_utils.hook_output('PostToolUse', context='hi')
        self.assertEqual(o, {'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': 'hi'}})

    def test_nothing_to_say(self):
        self.assertIsNone(pm_utils.hook_output('PreToolUse'))

    def test_no_registered_hook_prints_description(self):
        hooks = json.loads(_read(os.path.join(HOOKS_DIR, 'hooks.json')))['hooks']
        for event, groups in hooks.items():
            for g in groups:
                for h in g['hooks']:
                    script = h['command'].split('/hooks/')[1].split('"')[0]
                    path = os.path.join(HOOKS_DIR, script)
                    self.assertTrue(os.path.isfile(path), path)
                    text = _read(path)
                    self.assertNotIn('"description":', text, f'{script} still prints a "description" field')

    def test_registrations(self):
        hooks = json.loads(_read(os.path.join(HOOKS_DIR, 'hooks.json')))['hooks']
        self.assertEqual(sorted(hooks), ['PostToolUse', 'PreToolUse'])
        self.assertEqual(sum(len(g['hooks']) for groups in hooks.values() for g in groups), 2)


class TestPreDispatcher(unittest.TestCase):
    def test_secret_in_write_is_denied(self):
        deny, _ = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': 'x.py', 'content': f'TOKEN = "{FAKE_GH_TOKEN}"'}})
        self.assertIn('secret', deny)

    def test_secret_in_bash_is_denied(self):
        deny, _ = pre.run_checks({'tool_name': 'Bash', 'tool_input': {'command': f'curl -H "x: {FAKE_GH_TOKEN}"'}})
        self.assertIsNotNone(deny)

    def test_secret_in_multiedit_is_denied(self):  # v1.x did not scan MultiEdit
        deny, _ = pre.run_checks({'tool_name': 'MultiEdit', 'tool_input': {'file_path': 'x.py', 'edits': [
            {'old_string': 'a', 'new_string': 'b'}, {'old_string': 'c', 'new_string': FAKE_GH_TOKEN}]}})
        self.assertIsNotNone(deny)

    def test_clean_write_passes(self):
        deny, ctx = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': 'notes.txt', 'content': 'hello'}})
        self.assertIsNone(deny)
        self.assertEqual(ctx, [])

    def test_read_tool_is_ignored(self):
        self.assertEqual(pre.run_checks({'tool_name': 'Read', 'tool_input': {'file_path': 'x'}}), (None, []))

    def test_frozen_path_is_denied_and_secret_wins(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, '.pm-frozen-paths'), 'w', encoding='utf-8') as f:
                f.write('**/frozen_v1.html\n')
            old = os.getcwd()
            os.chdir(d)
            try:
                target = os.path.join(d, 'frozen_v1.html')
                deny, _ = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': target, 'new_string': 'x'}})
                self.assertIn('FROZEN', deny)
                deny2, _ = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': target, 'new_string': FAKE_GH_TOKEN}})
                self.assertIn('secret', deny2)  # the secret guard runs first
                deny3, _ = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': os.path.join(d, 'other.html'), 'new_string': 'x'}})
                self.assertIsNone(deny3)
            finally:
                os.chdir(old)

    def test_electron_rules(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'package.json'), 'w', encoding='utf-8') as f:
                json.dump({'devDependencies': {'electron': '30.0.0'}}, f)
            renderer = os.path.join(d, 'src', 'components', 'A.tsx')
            main_ts = os.path.join(d, 'electron', 'main.ts')
            deny, _ = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': renderer, 'new_string': 'window.alert("x")'}})
            self.assertIn('#746a', deny)
            deny, _ = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': renderer, 'content': "fetch('http://localhost:5050/x')"}})
            self.assertIn('#746b', deny)
            deny, ctx = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': main_ts, 'new_string': "ipcMain.handle('a', f)"}})
            self.assertIsNone(deny)
            self.assertTrue(any('#746c' in c for c in ctx))  # v1.x sent this to stderr, unseen
            deny, ctx = pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': renderer, 'new_string': 'const a = 1'}})
            self.assertEqual((deny, ctx), (None, []))

    def test_electron_rule_skips_non_electron_project(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'package.json'), 'w', encoding='utf-8') as f:
                json.dump({'dependencies': {'react': '18.3.1'}}, f)
            renderer = os.path.join(d, 'src', 'A.tsx')
            self.assertEqual(pre.run_checks({'tool_name': 'Edit', 'tool_input': {'file_path': renderer, 'new_string': 'window.alert(1)'}}), (None, []))

    def test_unversioned_overwrite_warns(self):
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, 'reports', 'status_report.html')
            os.makedirs(os.path.dirname(target))
            open(target, 'w').close()
            deny, ctx = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': target, 'content': '<p>x</p>'}})
            self.assertIsNone(deny)
            self.assertTrue(any('status_report_v2.html' in c for c in ctx))
            # a versioned name does not warn
            deny, ctx = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': target.replace('.html', '_v3.html'), 'content': 'x'}})
            self.assertEqual(ctx, [])

    def test_broken_check_does_not_disable_others(self):
        import source_file_protection
        original = source_file_protection.check
        source_file_protection.check = lambda data: 1 / 0
        try:
            deny, _ = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': 'x.py', 'content': 'safe'}})
            self.assertIsNone(deny)
            deny, _ = pre.run_checks({'tool_name': 'Write', 'tool_input': {'file_path': 'x.py', 'content': FAKE_GH_TOKEN}})
            self.assertIsNotNone(deny)
        finally:
            source_file_protection.check = original


class TestEndToEnd(unittest.TestCase):
    def test_pre_dispatcher_denies_over_stdin(self):
        code, out, _ = run_hook('pre_write_dispatcher.py', {'hook_event_name': 'PreToolUse', 'tool_name': 'Write',
                                                             'tool_input': {'file_path': 'x.py', 'content': FAKE_GH_TOKEN}})
        self.assertEqual(code, 0)
        self.assertEqual(out['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_pre_dispatcher_silent_when_clean(self):
        code, out, _ = run_hook('pre_write_dispatcher.py', {'tool_name': 'Bash', 'tool_input': {'command': 'git status'}})
        self.assertEqual((code, out), (0, None))

    def test_post_dispatcher_reaches_claude(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'probe.html')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(NESTED_CARD_HTML)
            code, out, _ = run_hook('post_write_dispatcher.py', {'hook_event_name': 'PostToolUse', 'tool_name': 'Write',
                                                                  'tool_input': {'file_path': f}})
            self.assertEqual(code, 0)
            hso = out['hookSpecificOutput']
            self.assertEqual(hso['hookEventName'], 'PostToolUse')
            self.assertIn('#774a', hso['additionalContext'])
            self.assertNotIn('description', out)

    def test_post_dispatcher_version_drift(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'standalone', 'v12', 'brief.md')
            os.makedirs(os.path.dirname(f))
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write('# Brief\n\n## Document Control\n| Version | v11 |\n| Updated | 3 Nov 2026 |\n')
            code, out, _ = run_hook('post_write_dispatcher.py', {'tool_name': 'Edit', 'tool_input': {'file_path': f}})
            self.assertEqual(code, 0)
            self.assertIn('Version drift', out['hookSpecificOutput']['additionalContext'])
            self.assertIn('v11', out['hookSpecificOutput']['additionalContext'])

    def test_post_dispatcher_silent_for_plain_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'notes.txt')
            open(f, 'w').close()
            self.assertEqual(run_hook('post_write_dispatcher.py', {'tool_name': 'Write', 'tool_input': {'file_path': f}})[:2], (0, None))


if __name__ == '__main__':
    unittest.main()
