"""Filename-only defense in depth; owner must inspect full content."""
import subprocess
from pathlib import PurePosixPath

FORBIDDEN_ROOTS = {"private", ".private", "workspace", "queue", "logs", "findings"}


def find_forbidden(tracked):
    bad = []
    for name in filter(None, tracked):
        p = PurePosixPath(name)
        if (
            p.parts[0] in FORBIDDEN_ROOTS
            or name.startswith(("benchmark/private/", "benchmark/results/"))
            or p.suffix.lower() == ".pdf"
            or p.name.startswith(".env")
            or p.name == "draft_author_note.md"
            or (
                p.name in {"finding.yaml", "finding.json"}
                and name != "templates/finding.json"
                and p.parts[0] != "published"
            )
        ):
            bad.append(name)
    return bad


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    bad = find_forbidden(tracked)
    if bad:
        raise SystemExit("Forbidden tracked paths: " + ", ".join(bad))
    print("Tracked paths passed basic screening; inspect contents manually.")


if __name__ == "__main__":
    main()
