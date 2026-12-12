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
