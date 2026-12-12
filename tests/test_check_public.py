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
            "owner_config.json",
            "answer_key.json",
            "result-a.json",
            "result-skeptic.json",
            "assessment.json",
            "tmp/finding.json",
        ]
        self.assertEqual(mod.find_forbidden(forbidden), forbidden)

    def test_content_screening_catches_leaks(self):
        mod = load_check_public()
        self.assertTrue(mod.find_content_issues("docs/disguised.txt", "%PDF-1.7\n..."))
        self.assertTrue(
            mod.find_content_issues(
                "docs/leak.json",
                '{"candidates": [{"pmcid": "PMC1234567", "screening": "pending"}]}',
            )
        )
        self.assertTrue(
            mod.find_content_issues("docs/score.json", '{"real_runs_enabled": true}')
        )
        self.assertTrue(
            mod.find_content_issues("docs/note.md", "Contact author at dr.smith@university.edu")
        )

    def test_content_screening_allows_safe_placeholders_and_tests(self):
        mod = load_check_public()
        self.assertEqual(
            mod.find_content_issues("docs/example.md", "Example: user@example.org"),
            [],
        )
        self.assertEqual(
            mod.find_content_issues(
                "tests/test_fixture.py",
                '{"pmcid": "PMC1234567", "screening": "pending"}',
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
