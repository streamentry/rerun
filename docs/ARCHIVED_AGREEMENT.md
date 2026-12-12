# Archived model agreement: supplementary empirical test

2026-12-12. This is an analysis of publicly released predictions, not a Rerun real-paper benchmark or a finding about a published review.

## Source

Yun, Pogrebitskiy, Marshall, Wallace (2024), Automatically Extracting Numerical Results from Randomized Controlled Trials with Large Language Models, PMLR 252. https://proceedings.mlr.press/v252/yun24a.html

Pinned repository: https://github.com/hyesunyun/llm-meta-analysis/tree/1bc768d4d098c727c9866eeff909297c38a3e84c
The authors report independently annotated and reconciled reference labels. We accessed the reference JSON and three archived prediction files through GitHub. No upstream files, text, paper identities, or per-record predictions are copied into Rerun. File-specific Git blob IDs and aggregate counts are in benchmark/archive_agreement_2026-12-12.json. Check the upstream data licensing before redistribution.

## Method

Use TEST records with binary outcomes only. Join archived predictions by exact record ID and confirm PMCID, outcome, intervention, comparator, split and outcome type agree with the separate reference file. The scorer accepts only exact two-arm, four-integer YAML-like tables (optional code fences), rejects unknowns, extra text, duplicate keys and invalid counts. Do not interpret prose or repair malformed output. Mark complete reference tables using the authors' completeness field and the same count validity checks. Compare all four counts exactly. Pair agreement accepts a row only if both parsed tables are valid and equal. GPT-4 + Mistral 7B is a cross-family comparison; GPT-4 + GPT-3.5 is a secondary comparison. These are historical model outputs, not independent Rerun agent runs. This exploratory rule was defined before calculating these aggregate results, but not preregistered.

## Observations

171 binary TEST records; 135 complete reference records across 43 unique trial reports; 36 incomplete references. Outcomes within trials are not independent observations.

| Rule | Accepted / 135 | Correct | Wrong | Wrong / accepted | Accepted / 36 incomplete references |
|---|---:|---:|---:|---:|---:|
| gpt4 | 120 | 99 | 21 | 17.5% | 15 |
| mistral7B | 69 | 24 | 45 | 65.2% | 17 |
| gpt35 | 84 | 45 | 39 | 46.4% | 16 |
| gpt4+mistral7B | 27 | 24 | 3 | 11.1% | 1 |
| gpt4+gpt35 | 46 | 42 | 4 | 8.7% | 4 |

Incomplete references cannot be scored as correct or incorrect. Some may have valid values under a different interpretation. The cross-family pair's three wrong agreements came from three separate trial reports. This is evidence that exact numeric agreement is not a sufficient verification gate, even with different model families. It reduces observed acceptance errors here while losing coverage (27/135 complete rows accepted). It does not estimate Rerun's finding precision or the clean-trial false-flag rate. Do not compare these rates directly with the M0 stop threshold, which uses different denominators and the full verification workflow.

## Implications

- Preserve explicit matching of outcome definition, time point, population, arm and source location. Numerical agreement by itself is insufficient.
- Measure coverage, correlated wrong agreements and abstention, not just accuracy conditional on acceptance.
- Evaluate newer models, the skeptical review and the complete gate system on the separate 20-review cohort; do not tune on that held-out cohort.
- A human must still check source evidence. No source annotation or model prediction was individually adjudicated by Rerun in this analysis.

## Reproduction

Node.js 18+; built-in modules only. On a network-connected machine, clone the upstream repository **outside** Rerun, pin the commit above and run:

~~~sh
node scripts/evaluate_archived_binary.cjs --self-test
node scripts/evaluate_archived_binary.cjs /absolute/path/to/pinned/llm-meta-analysis
~~~

The script emits aggregate counts only. The same parsing/scoring functions were executed against the actual four JSON files through the connected GitHub interface, along with eight synthetic parser/scoring assertions. The Node CLI wrapper and full Rerun suite were not executed locally in this session. Local Git clone failed DNS resolution. No Rerun paper was screened, benchmark-approved or flagged, and no milestone was reached.
