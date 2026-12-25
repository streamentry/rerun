# M0 benchmark execution

The local owner-side harness is implemented in rerun/benchmark_batch.py and rerun/benchmark_runner.py. It prepares exactly 20 clean and 20 planted cases and measures exact-cell agreement. It does not execute agents, authenticate human review attestations, or authorize a real batch.

## Ground truth

Use the prespecified discovery order and log exclusions. For the clean benchmark, require all source trials accessible and adjudicated (stricter than the 80% eligibility criterion for subsequent real investigations). Two distinct humans verify the full source table and matching definitions before recording attestations; adjudicate disagreements before freezing. Do not manufacture attestations. This is a practical stricter proposed benchmark gate, subject to owner approval. The harness requires 20 distinct review DOIs, reproducible clean data, five or more trials, and source provenance and counts per trial.

Save a JSON array of exactly 20 records in the external workspace, for example benchmark/adjudicated.json. The shape is in templates/benchmark_record.json. Keep full reported and corrected trial rows equal on a clean case. A person must also verify publication date, randomized design, primary outcome, actual OA status, and estimator details; structural validation cannot verify these facts.

From a pinned checkout:

~~~sh
python -m rerun.benchmark_runner prepare --workspace ../rerun-work --batch-id m0-v1 --input benchmark/adjudicated.json
~~~

The CLI creates benchmark/m0-v1/cases/ with 40 separate case files, and benchmark/m0-v1/owner/ with a secret answer key and completion receipt. The seed is owner-only. Case hashes are checked at scoring time; this detects changes but is not a cryptographic signature against a malicious owner. Never copy owner files to agent environments. Filesystem permissions alone do not isolate agents running as the same user.

If a harness file is ever copied into this repository by mistake, `scripts/check_public.py` rejects it by its path or name, and rejects a renamed copy by its hashes, job ID, case ID or reviewer ID. A renamed `score.json` (aggregate counts) or an edited extract without those fields is not caught, so still read the staged diff.

## What the benchmark measures

This is a controlled source-matching and correction benchmark: both the clean and planted numerical tables have newly calculated baseline displays at equal precision. Cases are provided as synthetic reported tables; extractors must check the referenced original trials, not compare with the real review's original forest plot to guess whether a case is planted. Arm/row swaps and digit reversals are attempted in a predefined rotating order, with valid alternatives recorded if unavailable. No selection based on severity. A row swap may leave a pooled estimate unchanged; such S3 cases test appropriate abstention.

The controlled benchmark does not measure the ability to extract the review's reported table from its original publication. A separate end-to-end, unmodified review check is necessary to measure that stage. Log unsupported and ambiguous cases. Do not generalize controlled scores to clinical or real-world accuracy.

Each case must be sent separately to extraction A and extraction B in fresh isolated contexts. Agents must not see other cases, answer keys or each other's answers. Give the skeptic an independently isolated context. The owner reviews the independent evidence and only records machine-verified labels when all original gates are met; the scoring function cannot establish independence or authenticate a label. No execution adapter is available yet.

## Score

One result per trial per case, with status checked and a flags array, or not-checkable and a reason. A flag records the exact cell, integer source number, and candidate or machine-verified status. Example shape in templates/benchmark_prediction.json.

After independent runs, save the complete reviewed result array as benchmark/predictions.json in the external workspace:

~~~sh
python -m rerun.benchmark_runner score --workspace ../rerun-work --batch-id m0-v1 --input benchmark/predictions.json
~~~

The score is written once to the owner directory. It checks exact-cell recall, S1/S2-eligible machine recall, complete eligible findings, clean flag rates using both all and checked trials, incorrect flags in any case, and missing trial accounting. It blocks on >10% clean checked-trial machine flag rate, no eligible S1/S2 cases, missing accounting, or any incorrect machine flag (a stricter stop than the original rate threshold). A lack of blockers is not approval, nor is recall sufficient without adequate coverage. Even zero recall is not acceptable evidence of efficacy; owner must examine all denominators, coverage, uncertainty and raw evidence before approving a benchmark. No real runs are enabled by this CLI.

Each rate and recall in the score also carries a two-sided 95% exact binomial (Clopper-Pearson) interval, in the `*_interval` fields and in the compact view. With zero flags in 20 checked clean trials the upper limit is still about 17%, so a zero count does not show a zero rate. The interval treats trials as independent; trials from one review are not, so real uncertainty is wider than shown. Intervals are reporting only: no blocker or threshold reads them. The implementation was checked against the closed forms for zero and all events and against the defining tail equations in exact arithmetic, not against an independent statistics package.

## Current status

Eight local tests passed on development copies (four new tests and four previous M0 tests). They used invented data and attestations solely as explicit software fixtures, including mutation generation, absence of labels from case payloads, exact-cell scoring, wrong severity, changed case detection and no-overwrite behavior. No real human attestations, independent extraction runs, or scientific discoveries are claimed.
