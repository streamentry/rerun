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

All three outputs agreed at relative tolerance 1e-12 on this dataset. Further reference cases, particularly DL at zero heterogeneity and explicit software convention checks, are needed.

## Discovery reference

Europe PMC REST documentation: https://europepmc.org/RestfulWebService. Candidate query uses PubMed records with PMC open-access availability, a bounded publication-date window and title/abstract keywords. This intentionally narrow query is a convenience sample, not a representative estimate of scientific error prevalence. Cursor traversal and deduplication are mock-tested. Live API connectivity was checked on 2026-12-18 with cutoff 2026-12-12 and limit 60, recording counts only and saving no snapshot: hitCount 33189, 2 pages, 66 rows scanned, 60 candidates, 6 rows without a PMCID despite `IN_PMC:y`. Snapshots now record `hit_count`, `rows_scanned` and `skipped` (missing/invalid PMCID, not open access, duplicate), so frame exclusions are visible to the screener. Whether PMCID-less rows should be resolved (for example via the PMID) rather than excluded is an owner protocol decision; the code still excludes them.

Four new local unit tests passed on the development copies. No independent agent extraction, human adjudication, live screening, or author contact occurred.
