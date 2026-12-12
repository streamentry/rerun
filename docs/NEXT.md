# M0 readiness — 2026-12-12

No real paper has been investigated; real-paper benchmark not run. Do not call this M0 achieved.

| Work | Status |
|---|---|
| IV fixed / DL random RR | Independent statsmodels comparison on one heterogeneous synthetic dataset |
| Common-effect MH RR, no correction | Reference example checked against published metafor BCG RR and CI and statsmodels point estimate |
| Europe PMC discovery | Implemented; mocked API test passed; live end-to-end request pending |
| Benchmark generation/scoring | First primitives: valid event-count perturbation/digit reversal, randomized pair ordering, exact-cell recall, clean flag rates, missing-coverage check |
| Agent isolation | Protocol only; no execution adapter or independent runs |
| Human-adjudicated benchmark (20 papers) | Not started |
| Real batch, human review, author confirmation | Blocked on benchmark approval, independent runs and owner budget |

## Next real action

Owner initializes local workspace, runs capped discovery, screens papers in frozen order and assigns the 20-analysis benchmark. Count only manually adjudicated clean analyses. Capture source and extraction provenance and the published method. Do not run a real batch on the strength of software tests.

## Remaining engineering

- Live Europe PMC smoke test; handle API failures without silently changing selection.
- Add arm/row swap mutations, severity-stratified scoring, false flags in unchanged cells of planted cases, full case manifest, and a held-out split. Current primitives are not the full benchmark.
- Add isolated extraction and skeptic execution adapters with no GitHub credentials, separate per-case read-only inputs, independent outputs and budget enforcement. No automatic machine-verification or status upgrade is implemented.
- Cross-check further numerical boundaries and exact published software conventions; measure unsupported-method coverage rather than expanding estimators prematurely.

No website, outreach automation, additional check types or identifiable candidate data in Git before the relevant owner-approved milestones.
