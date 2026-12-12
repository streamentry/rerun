# Benchmark data sources — investigation 2026-12-12

## Evidence and opportunities

1. Xu et al. (2022), BMJ, https://doi.org/10.1136/bmj-2021-069155. 829 pairwise adverse-event meta-analyses; human re-extraction and multiple cross-checks. A subset is reported available at https://osf.io/czyqa/; the complete dataset is available by author request. Do not contact anyone automatically.
2. SMART Safety (2023), https://pmc.ncbi.nlm.nih.gov/articles/PMC10589771/; dataset https://doi.org/10.17605/OSF.IO/G3MDU. 151 reviews, 629 meta-analyses, >2,300 RCTs, 10,069 rows; source counts cross-checked by researchers. Underlying reviews were selected from 2015–2020. Potential supplementary development benchmark only: it does not replace the 2020+ M0 cohort.
3. Fan et al. (2026), https://doi.org/10.1136/bmjebm-2025-114044; dataset https://osf.io/mjn5t/. Human-cross-checked reference data for 664 pediatric medication RCTs and a comparison against Claude 3.5 Sonnet; reported overall extraction error 6.6%, adverse-outcome error 7.6%. Potential independent trial-level development benchmark, not a validated meta-analysis-level ground truth set.

## Access limitations and protocol

The exact Europe PMC search could not be retrieved from the web client or alternate public content fetcher. OSF project pages did not expose dataset files through those clients. Direct Git/network access is unavailable in the local execution container. No rows from these datasets were imported, no licensing or file schema was independently inspected, and no real benchmark was run.

Owner: retrieve the public files using ordinary authorized access, inspect licenses and actual schemas, and keep records in the external workspace. Verify individual source accessibility, trial/outcome alignment and provenance before treating a count as ground truth. A published dataset is not automatically clean for the precise Rerun task.

Use supplementary datasets to develop and evaluate extraction before freezing the M0 protocol. Do not train or tune on the held-out 20-paper cohort. Do not relabel pre-2020 reviews or trial-only datasets as M0-eligible meta-analyses. Preserve the existing human-adjudication and author-first gates.

## Accessible supplementary benchmark (2026-12-12)

Yun et al. (2024), https://proceedings.mlr.press/v252/yun24a.html, publicly released human annotations and historical model predictions at https://github.com/hyesunyun/llm-meta-analysis. The reference JSON and three prediction files were retrieved successfully from pinned GitHub revision 1bc768d4d098c727c9866eeff909297c38a3e84c. Rerun computed aggregate agreement/error tradeoffs on 171 binary TEST records; 135 had complete reference counts. See ARCHIVED_AGREEMENT.md. This is trial-outcome-level data, not 20 qualifying clean meta-analyses. It cannot replace M0. No identifiable discrepancy about a review is reported.

## Recent review-level supplementary leads (2026-12-12)

MedSR-Bench, https://huggingface.co/datasets/halfmorepiece/MedSR-Bench, is a 100-review structured corpus described in https://doi.org/10.64898/2026.07.30.26359375. Pinned JSON access succeeded for 29 of the first 40 attempted files; 12 readable records have 50 structural binary-RR analysis-group matches. See MEDSR_SCREENING.md. The remaining files, publication dates, primary-outcome alignment, source OA, actual estimator and independent source truth remain unverified. This is a supplementary lead source, not an approved M0 benchmark.
