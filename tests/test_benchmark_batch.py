import copy
import unittest
from rerun.benchmark_batch import prepare, score, digest, display
from rerun.stats import CELLS, pool


def records():
    rows = [dict(id=str(i), treatment_events=a, treatment_total=40+i,
                 control_events=c, control_total=50+i)
            for i,(a,c) in enumerate([(12,3),(5,9),(3,12),(9,6),(8,10)])]
    analysis = dict(effect='RR', method='iv_fixed_rr', confidence=.95, independent_two_arm=True,
                    reported_trials=rows, corrected_trials=copy.deepcopy(rows),
                    published=display(pool(rows,'iv_fixed_rr')))
    return [dict(paper=dict(doi=f'10.0000/synthetic-{i}',year=2024,open_access=True,primary_analysis='synthetic outcome'),
                 analysis=copy.deepcopy(analysis), sources=[dict(trial_id=r['id'],url='https://example.invalid/trial',
                     outcome='synthetic',timepoint='day 1',population='synthetic',treatment_arm='A',control_arm='B',
                     open_access=True,location='invented',counts={k:r[k] for k in CELLS}) for r in rows],
                 human_reviews=[dict(reviewer_id=x,date='synthetic',decision='all-source-cells-verified') for x in ('fixture-a','fixture-b')])
            for i in range(20)]


class BatchTest(unittest.TestCase):
    def test_prepare_and_blind(self):
        source=records(); seed='synthetic-test-seed-00000000000000'
        cases,key=prepare(source,seed)
        self.assertEqual((cases,key),prepare(source,seed))
        self.assertEqual(len(cases),40)
        self.assertEqual(len({c['case_id'] for c in cases}),40)
        self.assertEqual(key['dataset_sha256'],digest(source))
        self.assertEqual({v['actual_kind'] for v in key['cases'].values() if v['mutations']},
                         {'arm-swap','row-swap','digit-reversal'})
        for c in cases:
            self.assertEqual(digest(c),key['cases'][c['case_id']]['input_sha256'])
            self.assertNotIn('corrected_trials',c['analysis'])
            self.assertTrue(all('counts' not in s and 'location' not in s for s in c['sources']))

    def test_bad_input_rejected(self):
        for failure in ('count','review','year','duplicate','source'):
            r=records()
            if failure=='count': r.pop()
            elif failure=='review': r[0]['human_reviews'].pop()
            elif failure=='year': r[0]['paper']['year']=2019
            elif failure=='duplicate': r[1]['paper']['doi']=r[0]['paper']['doi']
            else: r[0]['sources'][0]['counts']['treatment_events']+=1
            with self.assertRaises(ValueError): prepare(r,'x'*32)

    def test_score_exact_cell_and_severity(self):
        key={'cases':{'a':{'trial_ids':['t1','t2'],'mutations':[],'severity':None},
                      'b':{'trial_ids':['t1','t2'],'mutations':[dict(trial_id='t1',cell='control_events',source=4)],'severity':'S1'},
                      'c':{'trial_ids':['t1'],'mutations':[dict(trial_id='t1',cell='control_events',source=7)],'severity':'S3'}}}
        p=[dict(case_id=c,trial_id=t,status='checked',flags=[]) for c,v in key['cases'].items() for t in v['trial_ids']]
        p[2]['flags']=[dict(cell='control_events',source=4,status='machine-verified')]
        p[4]['flags']=[dict(cell='control_events',source=7,status='candidate')]
        r=score(key,p)
        self.assertEqual(r['candidate']['recall'],1)
        self.assertEqual(r['machine_verified']['recall'],1)
        self.assertEqual(r['eligible_complete_hits'],1)
        self.assertEqual(r['blockers'],[])
        self.assertFalse(r['real_runs_enabled'])
        # Uncertainty is reported beside every rate; small counts leave wide intervals.
        self.assertEqual(r['interval']['method'],'clopper-pearson')
        self.assertEqual(r['interval']['confidence'],.95)
        self.assertIn('independent',r['interval']['assumption'])
        lo,hi=r['machine_verified']['clean_rate_checked_interval']
        self.assertEqual(lo,0.0)
        self.assertAlmostEqual(hi,1-.025**.5,places=9)
        self.assertEqual(r['machine_verified']['clean_rate_all_interval'],[lo,hi])
        lo,hi=r['candidate']['recall_interval']
        self.assertAlmostEqual(lo,.025**.5,places=9)
        self.assertEqual(hi,1.0)
        p[3]['flags']=[dict(cell='control_events',source=9,status='machine-verified')]
        self.assertIn('incorrect-machine-flags',score(key,p)['blockers'])
        self.assertIn('missing-trial-accounting',score(key,p[:-1])['blockers'])
        unchecked=[dict(x,status='not-checkable',reason='synthetic',flags=[]) if x['case_id']=='a' else x for x in p]
        u=score(key,unchecked)['machine_verified']
        self.assertIsNone(u['clean_rate_checked_interval'])
        self.assertEqual(u['clean_rate_all_interval'][0],0.0)
        p[0]['flags']=[dict(cell='control_events',source=9,status='machine-verified')]
        self.assertIn('clean-machine-flag-rate',score(key,p)['blockers'])
        p[4]['flags'][0]['status']='machine-verified'
        self.assertEqual(score(key,p)['machine_verified']['wrong_or_non_target_flags'],3)


if __name__=='__main__': unittest.main()
