import argparse
import io
import json
import unittest
from rerun.presentation import add_view, emit, summary


class PresentationTest(unittest.TestCase):
    def test_default_json_unchanged(self):
        p = argparse.ArgumentParser()
        add_view(p)
        self.assertEqual(p.parse_args([]).format, 'json')
        self.assertEqual(p.parse_args(['--format', 'plain']).format, 'plain')
        result = {'machine_verified': False, 'status': 'calculation-only'}
        stream = io.StringIO()
        emit('impact', result, 'json', stream)
        self.assertEqual(stream.getvalue(), json.dumps(result, indent=2, allow_nan=False) + '\n')

    def test_calculation_not_verification(self):
        v = {'rr': .5, 'lower': .3, 'upper': .82}
        data = {'status': 'calculation-only', 'baseline': v, 'corrected': v,
                'provisional_severity': 'S3'}
        text = summary('reproduce', data)
        self.assertIn('\u2713 Baseline reproduced', text)
        self.assertIn('not a verified finding', text)
        self.assertIn('Provisional severity: S3', text)
        self.assertIn('RR 0.5 | CI 0.3 to 0.82', text)
        self.assertEqual(data['status'], 'calculation-only')

    def test_boundary_sensitivity_visible(self):
        v = {'rr': .5, 'lower': .3, 'upper': .82}
        data = {'status': 'calculation-only', 'baseline': v, 'corrected': v,
                'provisional_severity': 'S1', 'boundary_sensitive': ['corrected.rr']}
        self.assertIn('Rounds to the null, owner review needed: corrected.rr', summary('reproduce', data))
        impact = {'status': 'calculation-only', 'calculation': data, 'individual_trial_impacts': []}
        self.assertIn('Rounds to the null, owner review needed', summary('impact', impact))
        data['boundary_sensitive'] = []
        self.assertNotIn('Rounds to the null', summary('reproduce', data))
        self.assertNotIn('Rounds to the null', summary('impact', impact))
        impact['individual_trial_impacts'] = [
            {'trial_id': 'private-a', 'calculation': dict(data, boundary_sensitive=['corrected.upper'])},
            {'trial_id': 'private-b', 'calculation': data}]
        text = summary('impact', impact)
        self.assertIn('Single-trial results that round to the null, owner review needed: 1/2', text)
        self.assertNotIn('private-a', text)

    def test_baseline_failure_visible(self):
        data = {'status': 'cannot-reproduce-baseline', 'reason': 'published significance disagrees'}
        text = summary('reproduce', data, icons=False)
        self.assertIn('Baseline not reproduced: published significance disagrees', text)
        self.assertNotIn('Baseline reproduced', text)
        self.assertIn('No verification', text)

    def test_score_blockers_and_unknown_denominators(self):
        metrics = {'exact_cell_hits': 0, 'target_cells': 0, 'recall': None,
                   'clean_flagged_trials': 0, 'clean_rate_checked': None,
                   'wrong_or_non_target_flags': 1}
        data = dict(accounted=0, all_trials=5, checked=0, clean_checked=0, clean_trials=5,
                    candidate=metrics, machine_verified=metrics, eligible_complete_hits=0,
                    eligible_complete_findings=0, blockers=['missing-trial-accounting'])
        text = summary('score', data)
        self.assertIn('0/0 (Unknown)', text)
        self.assertIn('Blocked: missing-trial-accounting', text)
        self.assertIn('Real runs disabled; owner approval required', text)
        data['blockers'] = []
        self.assertIn('not approval', summary('score', data))

    def test_score_shows_intervals_when_present(self):
        metrics = {'exact_cell_hits': 3, 'target_cells': 4, 'recall': .75, 'recall_interval': [.1941, .9937],
                   'clean_flagged_trials': 0, 'clean_rate_checked': 0.0,
                   'clean_rate_checked_interval': [0.0, .1684], 'wrong_or_non_target_flags': 0}
        data = dict(accounted=24, all_trials=24, checked=24, clean_checked=20, clean_trials=20,
                    candidate=metrics, machine_verified=metrics, eligible_complete_hits=1,
                    eligible_complete_findings=1, blockers=[],
                    interval={'method': 'clopper-pearson', 'confidence': .95,
                              'assumption': 'synthetic assumption text'})
        text = summary('score', data, icons=False)
        self.assertIn('0/20 (0.0%, 95% interval 0.0% to 16.8%)', text)
        self.assertIn('3/4 (75.0%, 95% interval 19.4% to 99.4%)', text)
        self.assertIn('Intervals: clopper-pearson; synthetic assumption text', text)

    def test_stage_and_discovery_are_not_verified(self):
        self.assertIn('Not machine-verified', summary('stage', {'staged': 2}))
        self.assertIn('eligibility not verified', summary('discover', {'candidates': [], 'requested': 60}))
        self.assertIn('No real batch before benchmark approval and budget', summary('guide', {}))

    def test_plain_and_encoding_fallback(self):
        result = {'workspace': '/tmp/private'}
        stream = io.StringIO()
        emit('workspace', result, 'plain', stream)
        self.assertTrue(stream.getvalue().isascii())
        raw = io.BytesIO()
        ascii_stream = io.TextIOWrapper(raw, encoding='ascii')
        emit('workspace', result, 'compact', ascii_stream)
        ascii_stream.flush()
        self.assertEqual(raw.getvalue().decode('ascii'), stream.getvalue())

    def test_terminal_control_characters_removed(self):
        text = summary('workspace', {'workspace': '/tmp/\x1b[31m\nprivate'})
        self.assertNotIn('\x1b', text)
        self.assertEqual(len(text.splitlines()), 3)


if __name__ == '__main__':
    unittest.main()
