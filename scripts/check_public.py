"""Filename-only defense in depth; owner must inspect full content."""
import subprocess
from pathlib import PurePosixPath

tracked = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
bad = []
for name in filter(None, tracked):
    p = PurePosixPath(name)
    if p.parts[0] in {"private", ".private", "workspace", "queue", "logs", "findings"} or name.startswith(("benchmark/private/", "benchmark/results/")) or p.suffix.lower() == ".pdf" or p.name.startswith(".env") or p.name == "draft_author_note.md" or (p.name in {"finding.yaml", "finding.json"} and name != "templates/finding.json" and p.parts[0] != "published"):
        bad.append(name)
if bad:
    raise SystemExit("Forbidden tracked paths: " + ", ".join(bad))
print("Tracked paths passed basic screening; inspect contents manually.")
