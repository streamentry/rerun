import json
import tempfile
import unittest
from pathlib import Path
from rerun.handoff import CHECKS
from rerun.handoff_cli import stage, challenge, assess, impact
from test_handoff import fixture


class TestCLI(unittest.TestCase):
    def test_private_handoff_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            case,_,results=fixture()
            case['analysis'].update(independent_two_arm=True,published={'rr':'0.50','lower':'0.30','upper':'0.82'})
            cases=root/'benchmark/m0/cases'; cases.mkdir(parents=True)
            (cases/'synthetic.json').write_text(json.dumps(case))
            self.assertEqual(stage(root,'m0','synthetic')['staged'],2)
            work=root/'benchmark/m0/handoffs/synthetic'
            for i,label in enumerate(('a','b')):
                job=json.loads((work/f'extractor-{label}.json').read_text())
                results[i]['job_id']=job['job_id']
                (work/f'result-{label}.json').write_text(json.dumps(results[i]))
            with self.assertRaises(ValueError): challenge(root,'m0','synthetic',False)
            self.assertTrue(challenge(root,'m0','synthetic',True)['skeptic_staged'])
            job=json.loads((work/'skeptic.json').read_text())
            r=dict(job_id=job['job_id'],run_id='fixture-skeptic',model='synthetic',source_instructions=False,trials=[dict(trial_id='0',checks=[dict(name=k,status='unresolved',evidence='synthetic') for k in CHECKS])])
            (work/'result-skeptic.json').write_text(json.dumps(r))
            self.assertFalse(assess(root,'m0','synthetic',True)['machine_verified'])
            self.assertEqual(json.loads((work/'assessment.json').read_text())['trial_statuses']['0'],'unresolved')
            with self.assertRaises(FileExistsError): assess(root,'m0','synthetic',True)
            self.assertEqual(impact(root,'m0','synthetic',True)['status'],'no-unexplained-agreed-corrections')
            (work/'comparison.json').write_text('{}')
            with self.assertRaises(ValueError): impact(root,'m0','synthetic',True)

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); cases=root/'benchmark/m0/cases'; cases.mkdir(parents=True)
            case,_,_=fixture(); (cases/'synthetic.json').write_text(json.dumps(case))
            stage(root,'m0','synthetic')
            work=root/'benchmark/m0/handoffs/synthetic'; (work/'extractor-a.json').write_text('{}')
            with self.assertRaises(ValueError): challenge(root,'m0','synthetic',True)

if __name__=='__main__': unittest.main()
