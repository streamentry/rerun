# Supplementary benchmark lead screening — 2026-12-12

## Source and scope

MedSR-Bench: https://huggingface.co/datasets/halfmorepiece/MedSR-Bench
Pinned revision: 442193a550ebeb48dc48230cae3466f913e67857.
Related preprint: https://doi.org/10.64898/2026.07.30.26359375 (not treated as peer-reviewed evidence).
The dataset card reports 100 systematic reviews, 1,297 included RCT records and 2,144 predefined analysis groups. Its review-derived reference extraction tables are not independent re-extractions from trial sources. They can provide candidate analysis descriptions and reported counts for benchmark preparation, not proof that those counts are correct.

The published preprint describes recent reviews, but several retrieved records have a date field of 2022/12. The meaning of that field and actual review publication dates must be independently confirmed. Do not treat dataset IDs as verified unique review DOIs.

## Actual screening

A connected public content fetcher retrieved pinned JSON files in numeric order. The first 40 files were attempted. No suspected discrepancies, numerical comparisons, or author identities were used for selection. For each readable file, screen for a dataset date beginning with a year >=2020, exact Dichotomous and Risk Ratio labels, and at least five distinct study names, each mapping to exactly one included numeric PMID, with all mapped PMIDs distinct. Multiple analysis groups per record are possible.

| Metric | Count |
|---|---:|
| Files attempted | 40 |
| Files parsed | 29 |
| Unreadable files | 11 |
| Records with at least one structural match | 12 |
| Matching analysis groups | 50 |
| Verified M0-eligible reviews | 0 |

One JSON response was truncated at the 1,000,000-character boundary, and ten requests timed out. The 60 remaining files were not attempted. No inference about the full dataset is warranted. The detailed record-level inventory is kept outside Git; only aggregate data are public here.

## Reproduce and complete the structural scan

On a network-connected machine, initialize the external workspace as described in RUNBOOK.md. Install the Hugging Face CLI separately and fetch the pinned JSON files into that workspace (not into the public checkout):

~~~sh
hf download halfmorepiece/MedSR-Bench --repo-type dataset --revision 442193a550ebeb48dc48230cae3466f913e67857 --include 'MedSR-Bench-json/*.json' --local-dir ../rerun-work/datasets/medsr
python -m rerun.medsr_screen --workspace ../rerun-work --dataset-dir datasets/medsr/MedSR-Bench-json --limit 100
~~~

The scanner writes a no-overwrite private JSON inventory and prints only aggregate counts. It hashes local file bytes but cannot authenticate their upstream revision; the owner must retain the download receipt and verify the data provenance. Four local unit tests passed on synthetic fixtures (duplicate or ambiguous trial IDs, unsupported measures, old date fields, missing and malformed files). The CLI itself, full dataset download and complete repository test suite have not been executed here.

## Before any record enters the M0 benchmark

1. Identify the actual review DOI, publication date, full text and open-access status. Preserve the Europe PMC selection protocol; this supplementary source does not change the formal sampling frame.
2. Identify the primary pooled outcome reported in the abstract, not a convenient matching subgroup. Confirm the group is the actual main analysis, the trial list is complete, and the trials are independent randomized comparisons.
3. Recover the original reported four counts per trial and exact estimator/continuity-correction conventions. Reproduce the baseline. Check source accessibility and trial-report identity; PubMed indexing is not open access.
4. Independently re-extract source counts and obtain two genuine human review attestations. Do not assume the reference extraction tables are clean.
5. Freeze 20 distinct eligible clean reviews and use the existing benchmark harness. Obtain explicit owner approval before real investigation.

If the owner wishes to change the sampling source from the brief, record that amendment before selection; do not silently substitute the supplementary dataset or relax the gates. No authors have been contacted and no scientific finding has been made.

## Original-review triage (follow-up, 2026-12-12)

All 12 structurally matching files were revisited at the pinned revision. Candidate published review editions were located by matching review topics, and the relevant abstracts or article sections were inspected. This is preliminary source identification, not proof of the exact dataset source edition. No RCT numerical extraction or scientific error investigation was performed.

| Primary triage reason | Records |
|---|---:|
| Dataset-mapped primary trial list smaller than the corresponding candidate published analysis | 4 |
| Main outcome continuous rather than binary | 3 |
| Matching group is a subgroup, secondary outcome or sensitivity analysis rather than the main pooled result | 3 |
| Main analysis is a network meta-analysis | 2 |
| Ready to use as M0 benchmark ground truth | 0 |

These categories are mutually exclusive primary triage reasons for this shortlist, not final exclusions from the universe of potential reviews. Different trial-list lengths do not establish an error in either the original review or the supplementary dataset. Several candidates have additional unresolved issues, including estimator support, outcome selection and dependence. Exact edition linkage, full reported rows, source access and independent human review are not established. The private source-level triage inventory was provided to the owner outside Git. The Europe PMC exact discovery query remains inaccessible through the current web client.

**Decision:** do not spend further effort treating structurally matching dataset fragments as complete clean meta-analyses. The next bottleneck is the prespecified Europe PMC discovery result and actual complete reported trial tables. Keep the existing eligibility, human adjudication, isolation and approval gates. Do not expand statistical scope based solely on these leads.
