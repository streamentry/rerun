# Owner runbook

1. Clone the public repo and run unit tests. Pin a specific commit for each research run.
2. Create a local workspace outside every Git repository: python -m rerun init-workspace ../rerun-work. Restrict its filesystem permissions and backup access. Do not sync it to a public service. Research agents should run in an isolated environment without GitHub or email credentials.
3. Have humans adjudicate 20 clean real-paper benchmark analyses. Freeze the dataset and hidden mutation key; run the benchmark in separate isolated agent processes. Fill in benchmark results privately. Obtain owner approval; no real batch otherwise.
4. Owner writes an explicit run assignment in the workspace using templates/run.json: batch IDs, budget and benchmark approval. Reserve IDs centrally to avoid collisions. Never reuse run IDs.
5. Launch extraction A and B with separate fresh contexts, read-only source access and separate output paths. Compare results only after both finish. Run skeptic with independent context. An unavailable isolation mechanism blocks machine verification.
6. Use the full numerical dataset to reproduce the baseline and corrected estimates. Run the packet script in a fresh pinned Python environment. Calculator success never upgrades status automatically.
7. Owner reviews evidence, including denominator/timepoint/arms, severity, source locations and alternative explanations; send any note manually. Record author-notified date and disclosure deadline.
8. Owner prepares a separate sanitized release in published/ only after the window, human review and release approval. Review the complete staged diff, not just filenames. Do not copy working directories or raw correspondence. Correct promptly if new evidence changes the result.

## Stop/go dashboard (manual)

Track benchmark readiness, papers assigned/checked/not-checkable, trial coverage, candidate/verified counts, human precision (including pending), author response status and correction count. Owner determines M0/M1/M2 and applies brief stop conditions. No autonomous scheduling or outreach.
