# Compact CLI

The terminal is the current user interface. This change adds no website, new check type, or automatic approval.

- `python -m rerun guide`: short owner workflow (not live status).
- `--format compact`: consistent icons and labels, short numeric summaries, explicit next action and blockers.
- `--format plain`: the same information without icons; terminals unable to encode icons automatically fall back to text.
- `--format json`: structured details. Existing default output formats are preserved; discovery and MedSR screening still use their existing default output.
- All underlying private artifact files, status logic and exit codes are unchanged. The compact view rounds displayed RR and CI values to eight significant digits; use JSON for exact calculation output. No severity or verification decision is made from display rounding.
- Compact views never equate a reproduced number, a staged packet or a scored benchmark with a verified discrepancy. Unknown denominators remain unknown, and blocking reasons and owner approval stay visible.

Seven isolated local unit tests passed on the presentation module (default JSON, successful and failed reproduction, scoring blockers and undefined rates, unverified steps, plain/ASCII fallback, terminal-control stripping). The exact tested source and test blobs were checked before committing. The full repository and integrated CLI commands were not executed locally because the GitHub clone failed DNS resolution.

This is a usability change only; no scientific milestone has advanced.

## Local status

~~~sh
python -m rerun status --workspace ../rerun-work
python -m rerun status --workspace ../rerun-work --batch-id m0-v1
~~~

Compact mode is the default for the new command; plain and JSON are available. The summary shows the latest discovery cutoff (or select one using --cutoff), metadata row counts, an explicitly selected benchmark's file-presence counts, missing owner-config fields and one suggested next action.

Status does not execute the workflow, modify the workspace, read answer keys, authenticate evidence, or authorize real runs. It does not report identities or private data values. The command counts recognized files, not verified work, and does not read the score or comparison contents. Unknown discovery or unselected batches are not treated as zero completed investigations. Exit 0 means the informational summary was produced, including when blockers are present; invalid/unreadable inputs exit 2. A missing score or incomplete batch is never evidence that a check has passed.

Nine new tests passed locally using the exact source versions for the status module, CLI integration, renderer, workspace helper and calculator dependencies. Tests include compact/plain/JSON subprocess execution, missing and malformed inputs, symlink rejection, aggregate-only output and unchanged private files. Full repository tests and the full tracked-content check require CI or a full checkout; direct GitHub clone in the execution container failed DNS resolution.

No new scientific milestone or authorization is claimed.

## Compact failure views

For expected input, filesystem and API failures, compact/plain commands print two lines to stderr: a safe reason and one next action. Known protocol stops remain explicit; arbitrary exception details and private paths are omitted. Output never implies that an unsuccessful operation completed. Existing legacy/JSON diagnostic behavior and process exit statuses are preserved. Unexpected programming errors still propagate. No automatic retries, research gate changes, or workspace mutations are introduced by the presentation layer. Integration tests cover missing files across commands, plain/JSON compatibility, frozen snapshot preservation, network failure, and untrusted error text.
