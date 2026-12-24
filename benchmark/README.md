# Benchmark

Status: **not run; real batches blocked**.

The public repository contains protocol and synthetic examples only. The 20-paper adjudicated benchmark, mutation key and real-paper results belong in the external private workspace. The owner may later publish a sanitized aggregate report, not identifiable unreviewed findings.

Record:
- frozen protocol and code revision; dataset selection and adjudication process;
- clean trials total / checked / candidate false flags / machine-verified false flags;
- planted mutations total / detected candidates / machine-verified detections;
- missed errors, uncheckable cases, unsupported estimators, and coverage;
- rate denominators and uncertainty; whether the 10% clean flag threshold was exceeded;
- owner approval or reason for stopping.

The public unit tests do not establish real-world precision, recall, extraction reliability or author confirmation.

## Implemented primitives (not a completed benchmark)

`rerun.benchmark.planted_pair` creates a clean/planted pair from an already adjudicated analysis. Only permitted numerical input fields are copied. It regenerates displayed baseline values at identical precision so that formatting does not reveal labels. Keep its answer key, the seed, and original source rows in an owner-only location. Never give both paired cases to one extractor; provide each case independently with source references separately. A planted baseline is synthetic and never a statement about the original publication.

`score` expects actual independent-run predictions: case ID, trial ID, status, and exact cell/source number for flags. It does not authenticate evidence or promote any status; the owner must independently validate all machine-verified labels. Current implementation counts exact-cell planted recall and false-flagged trials in clean cases, with checked and total denominators. Missing trial accounting or a checked-clean machine-verified flag rate above 10% stops the run. A non-stop result is not approval. The batch score (`rerun.benchmark_batch.score`) adds a 95% exact binomial interval to each rate for the Uncertainty column of RESULT_TEMPLATE.md; it ignores clustering of trials within reviews, so treat it as a lower limit on uncertainty. Arm/row swaps, severity-aware denominators, full blinding infrastructure and human ground truth remain pending.
