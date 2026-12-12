import copy
import unittest
from rerun.handoff import compare, skeptic_job, review_skeptic, CHECKS
from rerun.impact import calculate
from test_handoff import fixture


def evidence():
    case,jobs,results=fixture()
    case['analysis'].update(independent_two_arm=True,published={'rr':'0.50','lower':'0.30','upper':'0.82'})
    c=compare(case,jobs,results,isolation_attested=True)
    j=skeptic_job(case,c)
    result=dict(job_id=j['job_id'],run_id='fixture-skeptic',model='synthetic',source_instructions=False,trials=[dict(trial_id='0',checks=[dict(name=k,status='ruled-out',evidence='synthetic',url='https://example.invalid',location='synthetic') for k in CHECKS])])
    a=review_skeptic(j,result,c['run_ids'],isolation_attested=True)
    return case,c,a


class ImpactTest(unittest.TestCase):
    def test_combined_and_individual(self):
        case,c,a=evidence(); r=calculate(case,c,a)
        self.assertEqual(r['status'],'calculation-only')
        self.assertEqual(r['analysis']['corrected_trials'][0]['treatment_events'],5)
        self.assertEqual(case['analysis']['reported_trials'][0]['treatment_events'],4)
        self.assertEqual(len(r['individual_trial_impacts']),1)
        self.assertFalse(r['machine_verified'])

    def test_unresolved_is_not_corrected(self):
        case,c,a=evidence(); a['trial_statuses']['0']='unresolved'
        self.assertEqual(calculate(case,c,a)['status'],'no-unexplained-agreed-corrections')

    def test_stale_cell_rejected(self):
        case,c,a=evidence(); c['trials'][0]['changes'][0]['reported']=9
        with self.assertRaises(ValueError): calculate(case,c,a)

if __name__=='__main__': unittest.main()
