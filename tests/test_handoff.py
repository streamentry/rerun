import copy
import unittest
from rerun.handoff import CELLS, CHECKS, extraction_jobs, compare, skeptic_job, review_skeptic


def fixture():
    rows = [dict(id=str(i), treatment_events=4, treatment_total=40, control_events=8, control_total=40) for i in range(5)]
    sources = [dict(trial_id=r['id'], url='https://example.invalid/trial/'+r['id'], outcome='synthetic', timepoint='day 1', population='ITT', treatment_arm='A', control_arm='B', secret=123) for r in rows]
    case = dict(case_id='synthetic', sources=sources, analysis=dict(effect='RR', method='iv_fixed_rr', confidence=.95, reported_trials=rows), answer_key='secret')
    jobs = extraction_jobs(case)
    results = []
    for i, j in enumerate(jobs):
        results.append(dict(job_id=j['job_id'],run_id='fixture'+str(i),model='synthetic-model',source_instructions=False,trials=[dict(trial_id=r['id'],status='checked',context={k:v for k,v in t.items() if k!='trial_id'},location='synthetic table',counts={k:(5 if k=='treatment_events' and r['id']=='0' else r[k]) for k in CELLS}) for r,t in zip(rows,j['targets'])]))
    return case,jobs,results


class TestHandoff(unittest.TestCase):
    def test_blinding_and_candidate(self):
        case,jobs,results=fixture()
        self.assertNotEqual(jobs[0]['job_id'],jobs[1]['job_id'])
        for j in jobs:
            self.assertNotIn('analysis',j)
            self.assertNotIn('answer_key',j)
            self.assertTrue(all('secret' not in t for t in j['targets']))
        self.assertRaises(ValueError,compare,case,jobs,results)
        out=compare(case,jobs,results,isolation_attested=True)
        self.assertEqual([r['status'] for r in out['trials']],['candidate']+['checked']*4)
        self.assertFalse(out['machine_verified'])
        skeptic=skeptic_job(case,out)
        self.assertNotIn('run_ids',skeptic)
        self.assertEqual(len(skeptic['candidates']),1)

    def test_disagreement_and_missing(self):
        case,jobs,results=fixture()
        results[1]['trials'][0]['counts']['treatment_events']=6
        self.assertEqual(compare(case,jobs,results,isolation_attested=True)['trials'][0]['status'],'unresolved')
        results[1]['trials'][0]['counts']['treatment_events']=5
        results[1]['trials'][0]['context']['timepoint']='day 2'
        self.assertEqual(compare(case,jobs,results,isolation_attested=True)['trials'][0]['status'],'unresolved')
        results[1]['trials'].pop()
        with self.assertRaises(ValueError): compare(case,jobs,results,isolation_attested=True)

    def test_run_provenance_and_instructions(self):
        case,jobs,results=fixture()
        results[1]['run_id']=results[0]['run_id']
        with self.assertRaises(ValueError): compare(case,jobs,results,isolation_attested=True)
        results[1]['run_id']='different'; results[0]['source_instructions']=True
        with self.assertRaises(ValueError): compare(case,jobs,results,isolation_attested=True)

    def test_skeptic_fail_closed(self):
        case,jobs,results=fixture()
        out=compare(case,jobs,results,isolation_attested=True); j=skeptic_job(case,out)
        result=dict(job_id=j['job_id'],run_id='fixture-skeptic',model='synthetic',source_instructions=False,trials=[dict(trial_id='0',checks=[dict(name=k,status='ruled-out',evidence='synthetic test evidence',url='https://example.invalid',location='synthetic') for k in CHECKS])])
        r=review_skeptic(j,result,out['run_ids'],isolation_attested=True)
        self.assertEqual(r['trial_statuses']['0'],'candidate-awaiting-numerical-and-owner-review')
        self.assertFalse(r['machine_verified'])
        result['trials'][0]['checks'][0]['status']='unresolved'
        self.assertEqual(review_skeptic(j,result,out['run_ids'],isolation_attested=True)['trial_statuses']['0'],'unresolved')
        result['trials'][0]['checks'][1]['status']='explained'
        self.assertEqual(review_skeptic(j,result,out['run_ids'],isolation_attested=True)['trial_statuses']['0'],'explained')
        result['trials'][0]['checks'].pop()
        with self.assertRaises(ValueError): review_skeptic(j,result,out['run_ids'],isolation_attested=True)

    def test_job_tamper(self):
        case,jobs,results=fixture(); jobs[0]['targets'][0]['outcome']='changed'
        with self.assertRaises(ValueError): compare(case,jobs,results,isolation_attested=True)

if __name__=='__main__': unittest.main()
