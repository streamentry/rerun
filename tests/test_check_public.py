import importlib.util
from pathlib import Path
import unittest


def load_check_public():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_public.py"
    spec = importlib.util.spec_from_file_location("check_public", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CheckPublicTest(unittest.TestCase):
    def test_allowed_paths_pass(self):
        mod = load_check_public()
        allowed = [
            "README.md",
            "AGENTS.md",
            "templates/finding.json",
            "published/2026/finding.json",
            "rerun/stats.py",
        ]
        self.assertEqual(mod.find_forbidden(allowed), [])

    def test_forbidden_paths_caught(self):
        mod = load_check_public()
        forbidden = [
            "private/notes.md",
            "queue/discovery-2026-12-12.json",
            "logs/run.md",
            "findings/2026/RR-2026-0001/report.md",
            "benchmark/private/key.json",
            "benchmark/results/score.json",
            "docs/paper.PDF",
            ".env.local",
            "draft_author_note.md",
            "tmp/finding.json",
        ]
        self.assertEqual(mod.find_forbidden(forbidden), forbidden)


if __name__ == "__main__":
    unittest.main()
