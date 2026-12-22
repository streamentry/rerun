# Numerical reference checks — 2026-12-12

These are calculator checks, not real-paper extraction results.

## MH common-effect RR

Reference: metafor's documented dat.bcg example, https://wviechtb.github.io/metafor/reference/rma.mh.html; counts: https://wviechtb.github.io/metafor/index.html. This is a standard public numerical example, not a paper under investigation.

| | Reference (rounded) | Rerun |
|---|---:|---:|
| RR | 0.6353 | 0.6352671851 |
| Lower 95% CI | 0.5881 | 0.5881287297 |
| Upper 95% CI | 0.6862 | 0.6861837827 |

statsmodels 0.14.6 StratifiedTable riskratio_pooled: 0.6352671851.

## Inverse variance RR

Independent comparison against statsmodels 0.14.6 effectsize_2proportions(statistic="rr") and combine_effects(method_re="chi2"), normal intervals. Synthetic rows (a,n,c,m): (3,40,8,45), (19,50,5,50), (5,40,12,45), (24,80,15,55), (9,44,13,50).

| Method | RR | Lower | Upper |
|---|---:|---:|---:|
| IV fixed | 1.0177141488 | 0.7162536415 | 1.4460549010 |
| IV DL | 0.9628629531 | 0.4888568521 | 1.8964755480 |

All three outputs agreed at relative tolerance 1e-12 on this dataset.

## DerSimonian–Laird reference cases — added 2026-12-23

Regression tests: `tests/test_reference_dl.py`. BCG is the public metafor example used above; the other tables are invented.

| Case | Q (df) | RR | Lower | Upper | tau² | Compared with |
|---|---:|---:|---:|---:|---:|---|
| BCG, IV fixed | 152.2330 (12) | 0.6503236196 | 0.6006990261 | 0.7040477708 | – | [metafor FE output](https://wviechtb.github.io/metafor/reference/rma.uni.html), log RR −0.4303 (−0.5097, −0.3509); statsmodels |
| BCG, DL | 152.2330 (12) | 0.4896241505 | 0.3449191352 | 0.6950377182 | 0.3087602629 | statsmodels 0.14.6 |
| Just above zero heterogeneity, DL | 4.1214 (4) | 0.8068677827 | 0.6162155960 | 1.0565062343 | 0.0028698879 | statsmodels 0.14.6 |
| Q below df, DL | 0.1667 (4) | 0.7681833834 | 0.5928983960 | 0.9952897739 | 0 | Cochrane rule below; statsmodels fixed-effect result |

Where statsmodels is used, the largest relative difference was below 1e-14. No published DL output for BCG was found on the metafor pages checked, so the DL rows rest on one independent implementation.

**Zero heterogeneity.** statsmodels 0.14.6 (`method_re="chi2"`) does not truncate a negative tau². On the last case it gives tau² = −0.0878 and undefined limits, so its random-effects output is not a valid reference there. Rerun follows the [Cochrane technical supplement to Chapter 10](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/technical-supplement-chapter-10-statistical-algorithms) (Handbook v6.5): tau² = max(0, …), and at tau² = 0 the weights equal the inverse-variance fixed-effect weights.

**RevMan "Mantel-Haenszel random-effects" is a different estimator.** The same supplement pools with inverse-variance weights but takes Q around the Mantel-Haenszel estimate. `iv_dl_rr` takes Q around the inverse-variance estimate. On BCG:

| | RR | Lower | Upper | tau² |
|---|---:|---:|---:|---:|
| `iv_dl_rr` | 0.4896 | 0.3449 | 0.6950 | 0.3088 |
| RevMan M-H random formula | 0.4896 | 0.3448 | 0.6952 | 0.3095 |

Both display as 0.49 (0.34 to 0.70). A two-decimal baseline match therefore does not show which method a review used. The second row is our own calculation from the published formula, not RevMan output.

The supplement (read 2026-12-23) also says RevMan originally had only DL, added REML in 2025, and now uses REML by default.

## Discovery reference

Europe PMC REST documentation: https://europepmc.org/RestfulWebService. Candidate query uses PubMed records with PMC open-access availability, a bounded publication-date window and title/abstract keywords. This intentionally narrow query is a convenience sample, not a representative estimate of scientific error prevalence. Cursor traversal and deduplication are mock-tested. Live API connectivity was checked on 2026-12-18 with cutoff 2026-12-12 and limit 60, recording counts only and saving no snapshot: hitCount 33189, 2 pages, 66 rows scanned, 60 candidates, 6 rows without a PMCID despite `IN_PMC:y`. Snapshots now record `hit_count`, `rows_scanned` and `skipped` (missing/invalid PMCID, not open access, duplicate), so frame exclusions are visible to the screener. Whether PMCID-less rows should be resolved (for example via the PMID) rather than excluded is an owner protocol decision; the code still excludes them.

Four new local unit tests passed on the development copies. No independent agent extraction, human adjudication, live screening, or author contact occurred.
