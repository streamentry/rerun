"""Path and content defense-in-depth screening; owner must still inspect diffs manually."""
from pathlib import Path, PurePosixPath
import re
import subprocess

FORBIDDEN_ROOTS = {"private", ".private", "workspace", "queue", "logs", "findings"}
FORBIDDEN_NAMES = {
    "draft_author_note.md",
    "owner_config.json",
    "answer_key.json",
    "result-a.json",
    "result-b.json",
    "result-skeptic.json",
    "assessment.json",
    "extractor-a.json",
    "extractor-b.json",
    "comparison.json",
    "skeptic.json",
    "impact.json",
    "adjudicated.json",
    "predictions.json",
}
# Written by benchmark_runner and handoff_cli under benchmark/<batch>/.
BATCH_DIRS = {"owner", "cases", "handoffs"}
SAFE_EMAIL_DOMAINS = {
    "example.com",
    "example.org",
    "example.net",
    "users.noreply.github.com",
}
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
QUEUE_PMCID_RE = re.compile(r'"pmcid"\s*:\s*"PMC\d+"')
QUEUE_PENDING_RE = re.compile(r'"screening"\s*:\s*"pending"')
# Values only a real harness file carries; templates and prose use null or placeholders.
BENCHMARK_ARTIFACT_RE = re.compile(
    r'"(?:case|input|key|comparison|assessment|skeptic_result)_sha256"\s*:\s*"[0-9a-f]{64}"'
    r'|"job_hashes"\s*:\s*\['
    r'|"job_id"\s*:\s*"[0-9a-f]{32}"'
    r'|"case_id"\s*:\s*"[0-9a-f]{24}"'
    r'|"reviewer_id"\s*:\s*"[^"]'
)
REAL_RUNS_ENABLED_RE = re.compile(r'"real_runs_enabled"\s*:\s*true\b')


def find_forbidden(tracked):
    bad = []
    for name in filter(None, tracked):
        p = PurePosixPath(name)
        if (
            p.parts[0] in FORBIDDEN_ROOTS
            or name.startswith(("benchmark/private/", "benchmark/results/"))
            or (len(p.parts) > 3 and p.parts[0] == "benchmark" and p.parts[2] in BATCH_DIRS)
            or p.suffix.lower() == ".pdf"
            or p.name.startswith(".env")
            or p.name in FORBIDDEN_NAMES
            or (
                p.name in {"finding.yaml", "finding.json"}
                and name != "templates/finding.json"
                and p.parts[0] != "published"
            )
        ):
            bad.append(name)
    return bad


def find_content_issues(name, text):
    p = PurePosixPath(name)
    if p.parts[0] == "tests" or name == "scripts/check_public.py":
        return []
    issues = []
    if text.startswith("%PDF-"):
        issues.append(f"{name}: PDF header detected")
    if QUEUE_PMCID_RE.search(text) and QUEUE_PENDING_RE.search(text):
        issues.append(f"{name}: discovery queue candidate payload detected")
    if BENCHMARK_ARTIFACT_RE.search(text):
        issues.append(f"{name}: private benchmark artifact detected")
    if p.suffix.lower() == ".json" and REAL_RUNS_ENABLED_RE.search(text):
        issues.append(f"{name}: real_runs_enabled=true in tracked JSON")
    for match in EMAIL_RE.finditer(text):
        domain = match.group(1).lower()
        if domain not in SAFE_EMAIL_DOMAINS:
            issues.append(f"{name}: non-placeholder email domain '{domain}'")
            break
    return issues


def screen_repo(root=Path(".")):
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=root
    ).decode().split("\0")
    bad_paths = find_forbidden(tracked)
    content_issues = []
    for name in filter(None, tracked):
        file_path = root / name
        if file_path.is_symlink() or not file_path.is_file():
            continue
        raw = file_path.read_bytes()
        if raw.startswith(b"%PDF-"):
            content_issues.append(f"{name}: PDF header detected")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        content_issues.extend(find_content_issues(name, text))
    return bad_paths, content_issues


def main():
    bad_paths, content_issues = screen_repo()
    problems = []
    if bad_paths:
        problems.append("Forbidden tracked paths: " + ", ".join(bad_paths))
    if content_issues:
        problems.append("Forbidden tracked content: " + "; ".join(content_issues))
    if problems:
        raise SystemExit("\n".join(problems))
    print("Tracked paths and content passed basic screening; inspect contents manually.")


if __name__ == "__main__":
    main()
