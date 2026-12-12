"""Synthetic integration checks for human-facing CLI failures."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
from rerun import discovery
from rerun.__main__ import init_workspace
from rerun.presentation import report_failure, run_cli


class CLIFailureTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'workspace'
        init_workspace(self.root)

    def invoke(self, module, *args, mode='compact'):
        return subprocess.run(
            [sys.executable, '-m', module, *args, '--format', mode],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, encoding='utf-8', timeout=10,
            env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})

    def test_human_views_hide_private_paths_and_tracebacks(self):
        missing = self.root / 'PRIVATE-IDENTIFIER'
        commands = [
            ('rerun', ('status', '--workspace', str(missing)), 2),
            ('rerun', ('reproduce', str(missing)), 2),
            ('rerun.discovery', ('--workspace', str(missing), '--cutoff', '2024-01-01', '--limit', '60'), 1),
            ('rerun.medsr_screen', ('--workspace', str(missing), '--dataset-dir', 'dataset'), 1),
            ('rerun.benchmark_runner', ('prepare', '--workspace', str(missing), '--batch-id', 'm0', '--input', 'input.json'), 1),
            ('rerun.handoff_cli', ('stage', '--workspace', str(missing), '--batch-id', 'm0', '--case-id', 'case'), 1),
        ]
        for module, args, code in commands:
            with self.subTest(module=module, args=args):
                r = self.invoke(module, *args)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(r.stdout, '')
                self.assertIn('\u26a0 Stopped:', r.stderr)
                self.assertIn('\u2192 Next:', r.stderr)
                self.assertNotIn('PRIVATE-IDENTIFIER', r.stderr)
                self.assertNotIn('Traceback', r.stderr)
                self.assertEqual(len(r.stderr.splitlines()), 2)

    def test_plain_and_preserved_legacy_exit(self):
        args = ('status', '--workspace', str(self.root), '--batch-id', '../unsafe')
        r = self.invoke('rerun', *args, mode='plain')
        self.assertEqual(r.returncode, 2)
        self.assertIn('Invalid batch ID', r.stderr)
        self.assertTrue(r.stderr.isascii())
        r = self.invoke('rerun', *args, mode='json')
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stderr, 'Stopped: Invalid batch ID\n')

    def test_failed_discovery_writes_no_snapshot(self):
        args = ['rerun.discovery', '--workspace', str(self.root),
                '--cutoff', '2024-01-01', '--limit', '60', '--format', 'compact']
        err, out = io.StringIO(), io.StringIO()
        with patch.object(sys, 'argv', args), patch.object(discovery, 'discover',
                side_effect=RuntimeError('Europe PMC network request failed')), redirect_stderr(err), redirect_stdout(out):
            self.assertEqual(discovery.main(), 1)
        self.assertIn('Europe PMC network request failed', err.getvalue())
        self.assertIn('do not substitute the query', err.getvalue())
        self.assertEqual(out.getvalue(), '')
        self.assertEqual(list((self.root/'queue').iterdir()), [])

    def test_discovery_never_overwrites_existing_snapshot(self):
        target = self.root/'queue/discovery-2024-01-01.json'
        target.write_text(json.dumps({'synthetic': 'fixture'}))
        before = target.read_bytes()
        r = self.invoke('rerun.discovery', '--workspace', str(self.root),
                        '--cutoff', '2024-01-01', '--limit', '60')
        self.assertEqual(r.returncode, 1)
        self.assertIn('do not overwrite', r.stderr)
        self.assertEqual(target.read_bytes(), before)

    def test_untrusted_exception_and_source_instructions(self):
        stream = io.StringIO()
        report_failure('challenge', ValueError('PRIVATE-IDENTIFIER\n\x1b[31m'), 'compact', stream)
        self.assertNotIn('PRIVATE-IDENTIFIER', stream.getvalue())
        self.assertNotIn('\x1b', stream.getvalue())
        stream = io.StringIO()
        report_failure('challenge', ValueError('Stop: source instructions or missing attestation'), 'plain', stream)
        self.assertIn('Stop; record privately and request owner review', stream.getvalue())

    def test_legacy_and_unexpected_exceptions_not_swallowed(self):
        def fail():
            raise ValueError('synthetic')
        with self.assertRaises(ValueError):
            run_cli('discover', 'json', fail)
        with self.assertRaises(ValueError):
            run_cli('discover', None, fail)
        with self.assertRaises(AssertionError):
            run_cli('discover', 'compact', lambda: self.fail('synthetic'))


if __name__ == '__main__':
    unittest.main()
