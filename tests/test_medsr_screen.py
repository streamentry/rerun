import copy
import json
import tempfile
import unittest
from pathlib import Path
from rerun.medsr_screen import screen_record, screen_directory


def fixture():
    return {'date': '2024/12', 'trials': [{'relation_type': 'include', 'study name': str(i),
              'pmid': str(i+100)} for i in range(6)], 'study group': [
              {'group num': '1.1', 'Data type': 'Dichotomous', 'Effect measure': 'Risk Ratio',
               'data_studies': '0,1,2,3,4,5'}]}


class ScreenTest(unittest.TestCase):
    def test_structural_lead_not_verified(self):
        r = screen_record(fixture())
        self.assertEqual(r['status'], 'structural-lead')
        self.assertEqual(r['matching_groups'][0]['mapped_distinct_pmids'], 6)
        self.assertNotIn('doi', r)

    def test_old_wrong_measure_and_too_few(self):
        for key, value in [('date','2019/12'), ('Effect measure','Odds Ratio'),
                           ('data_studies','0,1,2,3')]:
            rec = fixture()
            (rec if key == 'date' else rec['study group'][0])[key] = value
            self.assertEqual(screen_record(rec)['matching_groups'], [])

    def test_ambiguous_and_duplicate_pmids(self):
        rec = fixture(); rec['trials'][1]['pmid'] = rec['trials'][0]['pmid']
        self.assertEqual(screen_record(rec)['matching_groups'], [])
        rec = fixture(); another = copy.deepcopy(rec['trials'][0]); another['pmid'] = '999'
        rec['trials'].append(another)
        self.assertEqual(screen_record(rec)['matching_groups'], [])

    def test_missing_and_malformed_stay_visible(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            (path/'1.json').write_text(json.dumps(fixture()))
            (path/'3.json').write_text('{')
            result = screen_directory(path, 3)
            self.assertEqual(result['attempted'], 3)
            self.assertEqual(result['parsed'], 1)
            self.assertEqual(result['structural_leads'], 1)
            self.assertEqual(result['approved_m0_records'], 0)
            self.assertEqual(len(result['records'][0]['file_sha256']), 64)
            self.assertEqual([r['status'] for r in result['records']],
                             ['structural-lead','not-readable','not-readable'])

if __name__ == '__main__':
    unittest.main()
