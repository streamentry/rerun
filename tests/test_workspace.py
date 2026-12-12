import os
import tempfile
import unittest
from pathlib import Path
from rerun.workspace import location, private_root


class WorkspaceTest(unittest.TestCase):
    def test_symlinked_ancestor_above_root_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            real_parent = base / 'real_parent'
            real_ws = real_parent / 'ws'
            real_ws.mkdir(parents=True)
            os.chmod(real_ws, 0o700)
            (real_ws / 'owner_config.json').write_text('{}', encoding='utf-8')
            (real_ws / 'benchmark').mkdir()
            link_parent = base / 'link_parent'
            link_parent.symlink_to(real_parent)
            aliased_ws = link_parent / 'ws'

            self.assertEqual(private_root(aliased_ws), real_ws)
            resolved = location(aliased_ws, 'benchmark/out.json')
            self.assertEqual(resolved, real_ws / 'benchmark' / 'out.json')

    def test_symlinks_and_traversals_inside_workspace_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp).resolve() / 'ws'
            outside = Path(tmp).resolve() / 'outside'
            ws.mkdir()
            outside.mkdir()
            (ws / 'sub').mkdir()
            (ws / 'link_dir').symlink_to(outside)
            (ws / 'sub' / 'link_file.json').symlink_to(outside / 'secret.json')

            with self.assertRaises(ValueError):
                location(ws, '../outside/file.json')
            with self.assertRaises(ValueError):
                location(ws, str(outside / 'file.json'))
            with self.assertRaises(ValueError):
                location(ws, 'link_dir/file.json')
            with self.assertRaises(ValueError):
                location(ws, 'sub/link_file.json')
            with self.assertRaises(ValueError):
                location(ws, '.')


if __name__ == '__main__':
    unittest.main()
