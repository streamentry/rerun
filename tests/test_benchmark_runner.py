import json
import tempfile
import unittest
from pathlib import Path
from rerun.benchmark_runner import prepare_local, score_local
from rerun.workspace import private_root
from test_benchmark_batch import records


class RunnerTest(unittest.TestCase):
    def test_local_manifest_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'owner_config.json').write_text('{}')
            (root/'benchmark').mkdir()
            (root/'input.json').write_text(json.dumps(records()))
            self.assertEqual(private_root(root),root.resolve())
            self.assertEqual(prepare_local(root,'test','input.json')['cases_prepared'],40)
            with self.assertRaises(ValueError): prepare_local(root,'test','input.json')
            base=root/'benchmark/test'
            key=json.loads((base/'owner/answer_key.json').read_text())
            predictions=[dict(case_id=cid,trial_id=t,status='checked',flags=[]) for cid,v in key['cases'].items() for t in v['trial_ids']]
            (root/'predictions.json').write_text(json.dumps(predictions))
            file=next((base/'cases').glob('*.json'))
            original=file.read_text()
            file.write_text('{}')
            with self.assertRaises(ValueError): score_local(root,'test','predictions.json')
            file.write_text(original)
            result=score_local(root,'test','predictions.json')
            self.assertEqual(result['accounted'],200)
            self.assertFalse(result['real_runs_enabled'])
            self.assertTrue((base/'owner/score.json').exists())
            with self.assertRaises(FileExistsError): score_local(root,'test','predictions.json')


if __name__=='__main__': unittest.main()
