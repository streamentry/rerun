# Rerun

**Make published science more reproducible, one verified number at a time.**

Rerun is an open-source research-integrity project that checks whether numerical data in published meta-analyses match their original randomized trials. It reconstructs the published analysis before testing the effect of any correction.

Rerun reports discrepancies, not intentions. No finding is a clinical recommendation. No author or journal is contacted automatically.

## Status

M0: development; numerical reference checks and discovery/benchmark primitives implemented; real-paper benchmark not yet completed. No verified findings or author confirmations are claimed.

The initial scope is open-access RCT meta-analyses of binary outcomes, published from 2020 onward. The statistical backend supports inverse-variance risk ratios with fixed effects or DerSimonian–Laird random effects (positive cells), and common-effect Mantel–Haenszel RR with no continuity correction (some single-zero cells supported). Normal confidence intervals only. Other methods remain unsupported.

## Quick guide

```sh
python -m rerun guide
python -m rerun status --workspace ../rerun-work
python -m rerun reproduce examples/synthetic-analysis.json --format compact
```

| Symbol | Meaning |
|---|---|
| ✓ | Local step completed |
| ○ | Pending or unverified |
| ⚠ | Blocked or approval required |
| → | Next action |
| ▪ | Data |

Use `--format compact` on calculator, discovery, benchmark, screening and handoff commands. Use `--format plain` for text-only terminals, or `--format json` for structured results. Existing default outputs are unchanged. Compact numbers are displayed to eight significant digits; JSON and the private artifacts retain the original calculation precision. A completed local step is never a verified finding. The guide describes workflow order, not live milestone status. After initializing a private workspace, `status` shows discovery counts, missing config fields and one suggested next step. Add `--batch-id m0-v1` to see benchmark artifact counts. These are read-only file-presence counts, not verified progress or authorization.

## Start locally

Requires Python 3.11+; no third-party dependencies for the starter calculator.

~~~sh
git clone https://github.com/streamentry/rerun.git
cd rerun
python -m unittest discover -s tests -v
python -m rerun reproduce examples/synthetic-analysis.json
python -m rerun init-workspace ../rerun-work
~~~

For owner-supervised benchmark preparation, discover up to 60 unscreened candidates into the separate workspace:

~~~sh
python -m rerun.discovery --workspace ../rerun-work --cutoff 2026-12-12 --limit 60
~~~

The network command requires Europe PMC access. It never marks papers eligible or checks discrepancies. See [M0 readiness](docs/NEXT.md).

Read [RERUN_BRIEF.md](RERUN_BRIEF.md), [AGENTS.md](AGENTS.md) and [methodology](docs/METHODOLOGY.md) before assigning a batch.

The workspace is a separate local directory, never a git repository. Keep real-paper queues, flags, audit logs, and correspondence there. Research agents must have no GitHub write credentials. Only the owner can publish reviewed, redacted findings after responsible disclosure. Public contributors should work on code or synthetic fixtures, not post identifiable candidate findings in issues or pull requests.

## Roadmap

- M0: check 20 eligible meta-analyses and obtain one author confirmation.
- M1: five confirmations and human-reviewed precision >=80%.
- M2: 25 confirmations, one published correction, three external contributors.

A real benchmark on 20 independently adjudicated analyses is mandatory before any real batch. Synthetic tests validate code, not extraction accuracy.

## License

Code: MIT. Original benchmark data and published findings: CC BY 4.0 where rights permit. Third-party material retains its original rights.

## Benchmark preparation

See [candidate benchmark data sources](docs/BENCHMARK_SOURCES.md) and [the owner-side benchmark CLI](docs/BENCHMARK_EXECUTION.md). The harness prepares 40 blinded cases from 20 genuinely adjudicated analyses. No real-paper benchmark or author-confirmed finding has been completed.

## Execute the mission

For a network-connected local agent, use [the execution handoff](docs/EXECUTION_HANDOFF.md). It preserves all benchmark, privacy, budget and author-first gates. This is an execution guide, not a new benchmark result.
