# Rerun: project brief

Version 0.2 — 2026-12-12. Owner: streamentry. Status: bootstrap; real-paper validation not started.

## Goal

Build a public, trusted record of reproducible numerical discrepancies in published science, with authors informed before findings are released. Rerun checks numbers, does not infer intent, and prioritizes precision over recall.

## Why

Xu et al., BMJ 2022 (https://doi.org/10.1136/bmj-2021-069155), examined 829 pairwise meta-analyses of adverse events from RCTs published in 2015–2020. In this specific sample, 66.8% had at least one extraction error. Among 288 assessed for impact, errors changed effect direction in 3.5% and statistical significance in 6.6%. This is evidence for targeting extraction discrepancies, not an estimate for all scientific papers or all meta-analyses.

## Milestones

| Milestone | Target | Evidence |
|---|---|---|
| M0 | 20 meta-analyses checked; 1 author-confirmed discrepancy | The method can find real errors |
| M1 | 5 confirmations; human-reviewed precision >=80% | Reliability |
| M2 | 25 confirmations; 1 published correction; 3 outside contributors | External trust |

Precision = human-agreed true errors / all adjudicated machine-verified flags. Report pending reviews separately, and do not silently exclude disputes or false positives. The owner alone declares milestones reached.

## Stop conditions

- After M0, stop if fewer than half of machine-verified flags survive human review.
- Stop after 40 papers if no author confirms a discrepancy.
- Pause immediately if a published finding is wrong; investigate, append a correction or retraction, and fix the check before further work.
- No real batch before the owner approves the real-paper benchmark and its results.

## Scope through M1

One check: binary-outcome data extraction discrepancies in open-access meta-analyses of randomized trials, published 2020 or later, at least five trials and >=80% source trials open access. Source selection: Europe PMC, restricted to open-access material; manually confirm eligibility and analysis type. Preselect the abstract's main pooled outcome; if ambiguous, record and skip rather than cherry-pick. Unsupported estimators, complex dependence structures or inaccessible sources are not checkable.

No additional check types, website, social-media outreach, clinical advice or claims about intent until M1 (and no automated outreach at any stage).

## Public repository and private workspace

The single public repository is streamentry/rerun: code, public protocol, synthetic fixtures, owner-approved aggregate benchmark results and properly disclosed findings only.

A separate local, non-Git workspace holds the real-paper queue, full evidence, logs, drafts, benchmark labels and all candidate or unreviewed findings. No researcher-identifying candidate data in Git objects, issues, PRs, CI logs, remote telemetry or public artifacts. The owner alone transfers a reviewed and redacted release packet into published/. Agents have no GitHub write credentials. Gitignore is only defense in depth; do not rely on deleting a commit.

## Status lifecycle

candidate -> explained | unresolved | machine-verified -> human-verified -> author-notified -> confirmed | disputed | no-response -> published -> corrected/retracted

Agents stop at machine-verified. The owner controls all subsequent states. No release before the disclosure period ends (default 45 days after author notification), including for confirmed findings; the owner documents disputes, responses and release rationale. No publication without owner approval. A no-response is not author confirmation.

## Severity

S1: a correction changes effect direction (across the null) or two-sided statistical significance.
S2: the point estimate moves by more than 10% relative to the reported estimate, without S1.
S3: other numerical changes. Only S1/S2 eligible for machine-verified packets. Record exact effect scale, confidence level, baseline reproduction tolerance and uncertainty. A boundary-sensitive result requires owner review, not automatic promotion.

## Load-bearing assumptions

1. Independent agents can match careful human extraction; test in a blinded, human-adjudicated real-paper benchmark.
2. Authors will respond to concise, well-supported notes; test at M0.
3. Adequate open-access sources and reproducible methods exist; measure coverage in the first 20 papers.

Finding discrepancies is easier than obtaining corrections. Do not equate an internally reproduced calculation with a confirmed scientific error.

## Owner responsibilities

Set the per-paper budget and batch; approve benchmark and protocol changes; adjudicate flags; send all correspondence; decide on disclosure and publication; manage any corrections.
