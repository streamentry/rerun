import copy
import unittest
from rerun.stats import pool, reproduce
from rerun.benchmark import planted_pair, score
from rerun.discovery import discover


def row(i, a=4, n=40, c=8, m=40):
    return dict(id=str(i), treatment_events=a, treatment_total=n,
                control_events=c, control_total=m)


class M0Test(unittest.TestCase):
    def test_mh_public_reference(self):
        # dat.bcg and published rma.mh(RR) output from metafor documentation.
        # https://wviechtb.github.io/metafor/reference/rma.mh.html
        # https://wviechtb.github.io/metafor/index.html
        raw = [(4,119,11,128),(6,300,29,274),(3,228,11,209),
               (62,13536,248,12619),(33,5036,47,5761),(180,1361,372,1079),
               (8,2537,10,619),(505,87886,499,87892),(29,7470,45,7232),
               (17,1699,65,1600),(186,50448,141,27197),(5,2493,3,2338),
               (27,16886,29,17825)]
        rows = [row(i,a,a+b,c,c+d) for i,(a,b,c,d) in enumerate(raw)]
        got = pool(rows, 'mh_fixed_rr')
        for k, expected in [('rr', .6353), ('lower', .5881), ('upper', .6862)]:
            self.assertAlmostEqual(got[k], expected, places=4)

    def test_mh_zero_boundaries(self):
        self.assertGreater(pool([row(1, a=0), row(2)], 'mh_fixed_rr')['rr'], 0)
        for rows in ([row(1,a=0,c=0), row(2)], [row(1,a=0), row(2,a=0)],
                     [row(1,a=40,c=40), row(2)]):
            with self.assertRaises(ValueError):
                pool(rows, 'mh_fixed_rr')

    def test_benchmark_blinding_and_scoring(self):
        rows = [row(i) for i in range(5)]
        data = dict(effect='RR', method='iv_fixed_rr', confidence=.95,
                    independent_two_arm=True, published=dict(rr='0.50', lower='0.30', upper='0.82'),
                    reported_trials=rows, corrected_trials=copy.deepcopy(rows), secret='not an agent input')
        cases, truth = planted_pair(data, 42)
        self.assertEqual((cases, truth), planted_pair(data, 42))
        self.assertEqual(len(cases), 2)
        self.assertTrue(all('corrected_trials' not in c['analysis'] and 'secret' not in c['analysis'] for c in cases))
        predictions = [dict(case_id=cid, trial_id=t, status='checked') for cid,v in truth.items() for t in v['trial_ids']]
        for cid, item in truth.items():
            for m in item['mutations']:
                predictions.append(dict(case_id=cid, trial_id=m['trial_id'], status='candidate', cell=m['cell'], source=m['source']))
        result = score(truth, predictions)
        self.assertEqual(result['candidate']['planted_recall'], 1)
        self.assertEqual(result['machine-verified']['planted_recall'], 0)
        self.assertEqual(result['machine-verified']['clean_flag_rate_all'], 0)
        self.assertFalse(result['stop'])
        clean_id = next(k for k,v in truth.items() if not v['mutations'])
        predictions.append(dict(case_id=clean_id, trial_id='0', status='machine-verified', cell='treatment_events', source=5))
        self.assertTrue(score(truth, predictions)['stop'])
        self.assertTrue(score(truth, [])['stop'])

    def test_discovery_snapshot(self):
        rows = [dict(pmcid='PMC123', doi='10.1/AA', isOpenAccess='Y'),
                dict(pmcid='PMC456', doi='10.1/aa', isOpenAccess='Y'),
                dict(pmcid='PMC789', isOpenAccess='N'),
                dict(pmcid='PMC999', isOpenAccess='Y')]
        calls = []
        def fake(params):
            calls.append(params)
            return {'resultList': {'result': rows}, 'nextCursorMark': 'next'}
        snapshot = discover('2025-12-31', 2, get=fake, delay=lambda _: None)
        self.assertEqual([r['pmcid'] for r in snapshot['candidates']], ['PMC123', 'PMC999'])
        self.assertEqual(len(calls), 1)
        self.assertIn('OPEN_ACCESS:y', calls[0]['query'])
        self.assertTrue(all(r['screening']=='pending' for r in snapshot['candidates']))


if __name__ == '__main__':
    unittest.main()
