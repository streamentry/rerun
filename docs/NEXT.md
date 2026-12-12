# M0 readiness — 2026-12-12

No real paper has been investigated; real-paper benchmark not run. Do not call this M0 achieved.

| Work | Status |
|---|---|
| IV fixed / DL random RR | Reference comparison documented |
| Common-effect MH RR, no correction | Reference comparison documented |
| Europe PMC discovery | Mock-tested; live query inaccessible in current environment |
| Benchmark ground-truth sources | Three published leads identified; raw dataset access/schema/license not verified |
| Blinded owner-side batch CLI | Implemented and locally unit-tested; 20 pairs, three mutation types, severity-aware scoring, input hashes, no overwrites |
| Agent isolation | Protocol only; no execution adapter or independent runs |
| Human-adjudicated benchmark (20 papers) | Not started |
| Real batch, human review, author confirmation | Blocked on benchmark approval, independent runs and owner budget |

## Next real action

Retrieve the public external benchmark datasets and initialize the private workspace. See BENCHMARK_SOURCES.md and BENCHMARK_EXECUTION.md. Preserve the distinction between supplementary trial-level validation and the 2020+ M0 cohort. Obtain genuine human adjudication of 20 clean analyses. Do not substitute fixtures or fabricate reviewer attestations.

## Remaining engineering

- Obtain live Europe PMC access and verify exact query and response schema.
- Execute each benchmark case in isolated extraction A, extraction B, and skeptic environments; restrict filesystem access and credential scope. No automatic machine-verification or status upgrade is implemented.
- Add separate unmodified-paper end-to-end review-table extraction assessment, coverage and uncertainty reporting, and independent held-out validation.
- Authenticate review evidence, enforce owner budget, and obtain owner approval before any real batch.

No website, outreach automation, additional check types or identifiable candidate data in Git before the relevant owner-approved milestones.
