import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from rerun.status import snapshot


class StatusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.root.chmod(0o700)
        (self.root / 'queue').mkdir()
        (self.root / 'benchmark').mkdir()
        self.config = dict(benchmark_approved=False, real_runs_enabled=False,
                           paper_budget_seconds=None, batch=[])
        self.put('owner_config.json', self.config)

    def put(self, name, value):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value))
        return p

    def discover(self, cutoff, count=1):
        return self.put(f'queue/discovery-{cutoff}.json',
                        dict(cutoff=cutoff, requested=60,
                             candidates=[{'private': 'SECRET'} for _ in range(count)]))

    def test_empty_workspace(self):
        result = snapshot(self.root)
        self.assertIsNone(result['discovery'])
        self.assertIsNone(result['batch_artifacts'])
        self.assertEqual(len(result['blockers']), 4)
        self.assertIn('Run discovery', result['next_action'])
        self.assertFalse(result['authorization_checked'])

    def test_discovery_latest_and_explicit(self):
        self.discover('2024-01-01')
        self.discover('2025-01-01', 2)
        self.assertEqual(snapshot(self.root)['discovery']['rows'], 2)
        self.assertEqual(snapshot(self.root, cutoff='2024-01-01')['discovery']['rows'], 1)
        self.assertIsNone(snapshot(self.root, cutoff='2026-01-01')['discovery'])
        self.assertNotIn('SECRET', json.dumps(snapshot(self.root)))

    def test_batch_presence_not_verification(self):
        self.discover('2025-01-01')
        case = 'a' * 24
        self.put(f'benchmark/test/cases/{case}.json', 'SECRET')
        work = f'benchmark/test/handoffs/{case}/'
        for name in ('manifest.json','extractor-a.json','extractor-b.json','result-a.json',
                     'result-b.json','comparison.json','skeptic.json','result-skeptic.json',
                     'assessment.json','impact.json'):
            self.put(work + name, 'SECRET')
        self.put('benchmark/test/owner/complete.json', 'SECRET')
        self.put('benchmark/test/owner/score.json', 'SECRET')
        self.put('benchmark/test/owner/answer_key.json', 'SECRET')
        files_before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = snapshot(self.root, 'test')
        files_after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(files_before, files_after)
        counts = result['batch_artifacts']
        self.assertEqual([counts[k] for k in ('case_files','staged','paired_results','compared',
                                             'skeptic_packets','skeptic_results','assessed','impacts')], [1]*8)
        self.assertTrue(counts['score_file'])
        self.assertIn('incomplete', result['next_action'])
        self.assertNotIn('SECRET', json.dumps(result))
        self.assertNotIn(case, json.dumps(result))

    def test_owner_config_not_authorization(self):
        self.config.update(benchmark_approved=True, real_runs_enabled=True,
                           paper_budget_seconds=60, batch=['SECRET'])
        self.put('owner_config.json', self.config)
        r = snapshot(self.root)
        self.assertEqual(r['blockers'], [])
        self.assertFalse(r['authorization_checked'])
        self.assertNotIn('SECRET', json.dumps(r))

    def test_invalid_and_symlink_paths_rejected(self):
        with self.assertRaises(ValueError):
            snapshot(self.root, '../outside')
        with self.assertRaises(ValueError):
            snapshot(self.root, cutoff='../../outside')
        target = self.put('benchmark/other.json', {})
        (self.root/'queue/discovery-2025-01-01.json').symlink_to(target)
        with self.assertRaises(ValueError):
            snapshot(self.root)

    def test_bad_latest_never_falls_back(self):
        self.discover('2024-01-01')
        self.put('queue/discovery-2025-01-01.json', {})
        with self.assertRaises(ValueError):
            snapshot(self.root)

    def test_complete_batch_next_action(self):
        self.discover('2025-01-01')
        for i in range(40):
            self.put(f'benchmark/test/cases/{i:024x}.json', {})
        self.put('benchmark/test/owner/complete.json', {})
        self.assertIn('Stage missing', snapshot(self.root, 'test')['next_action'])
        self.put('benchmark/test/owner/score.json', {})
        self.assertIn('Review score', snapshot(self.root, 'test')['next_action'])


    def test_cli_modes(self):
        self.discover('2025-01-01', 2)
        cmd = [sys.executable, '-m', 'rerun', 'status', '--workspace', str(self.root)]
        def run(*args):
            return subprocess.run(cmd + list(args), cwd=Path(__file__).resolve().parents[1],
                                  capture_output=True, text=True, encoding='utf-8', timeout=10,
                                  env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        compact = run()
        self.assertEqual(compact.returncode, 0, compact.stderr)
        self.assertIn('\u2192 Next:', compact.stdout)
        self.assertIn('2/60', compact.stdout)
        self.assertIn('no verification or authorization', compact.stdout)
        self.assertNotIn('SECRET', compact.stdout)
        plain = run('--format', 'plain')
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertTrue(plain.stdout.isascii())
        structured = run('--format', 'json')
        self.assertEqual(structured.returncode, 0, structured.stderr)
        self.assertEqual(json.loads(structured.stdout), snapshot(self.root))
        failed = run('--batch-id', '../outside')
        self.assertEqual(failed.returncode, 2)
        self.assertIn('Invalid batch ID', failed.stderr)

    def test_batch_symlink_not_counted(self):
        case = 'b' * 24
        target = self.put('benchmark/other.json', {})
        cases = self.root / 'benchmark/test/cases'
        cases.mkdir(parents=True)
        (cases / (case + '.json')).symlink_to(target)
        with self.assertRaises(ValueError):
            snapshot(self.root, 'test')


if __name__ == '__main__':
    unittest.main()
