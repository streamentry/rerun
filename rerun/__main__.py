"""Local-only CLI; no publication or author contact capability."""
import argparse
import json
import sys
from pathlib import Path
from .stats import reproduce
from .presentation import add_view, emit, safe, report_failure
from .status import snapshot


def init_workspace(path):
    root = Path(path).expanduser().resolve()
    checkout = Path(__file__).resolve().parents[1]
    if root == checkout or checkout in root.parents or root in checkout.parents:
        raise ValueError("Workspace must be separate from repository")
    if any((p / ".git").exists() for p in (root, *root.parents)):
        raise ValueError("Workspace must not be inside any Git repository")
    if root.exists():
        raise ValueError("Choose a new workspace directory")
    root.mkdir(mode=0o700, parents=True)
    for name in ("queue", "findings", "logs", "benchmark/results", "benchmark/hidden", "runs"):
        (root / name).mkdir(mode=0o700, parents=True)
    (root / "owner_config.json").write_text(json.dumps({
        "benchmark_approved": False, "paper_budget_seconds": None,
        "batch": [], "real_runs_enabled": False
    }, indent=2) + "\n")
    return {"workspace": str(root), "real_runs_enabled": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reproduce")
    r.add_argument("analysis", type=Path)
    add_view(r)
    w = sub.add_parser("init-workspace")
    w.add_argument("path")
    add_view(w)
    g = sub.add_parser("guide", help="Show the short owner workflow")
    add_view(g, default="compact")
    t = sub.add_parser("status", help="Read-only local artifact counts and next step")
    t.add_argument("--workspace", required=True)
    t.add_argument("--batch-id")
    t.add_argument("--cutoff", help="Select a discovery snapshot; default: latest cutoff")
    add_view(t, default="compact")
    args = p.parse_args()
    try:
        if args.cmd == "status":
            emit("status", snapshot(args.workspace, args.batch_id, args.cutoff), args.format)
            return 0
        if args.cmd == "guide":
            emit("guide", {"workflow": ["discover", "human-adjudication", "benchmark", "independent-evidence", "owner-approval", "human-review-and-disclosure"], "details": "docs/EXECUTION_HANDOFF.md", "note": "Workflow guide, not live progress"}, args.format)
            return 0
        if args.cmd == "reproduce":
            result = reproduce(json.loads(args.analysis.read_text()))
        else:
            result = init_workspace(args.path)
        emit("reproduce" if args.cmd == "reproduce" else "workspace", result, args.format)
        return 2 if result.get("status") == "cannot-reproduce-baseline" else 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as e:
        if args.format in ("compact", "plain") and args.cmd != "guide":
            report_failure("workspace" if args.cmd == "init-workspace" else args.cmd, e, args.format)
        elif args.cmd == "status":
            message = "Unreadable local status input" if isinstance(e, OSError) else safe(e)
            print("Stopped: " + message, file=sys.stderr)
        else:
            print("Stopped: " + str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
