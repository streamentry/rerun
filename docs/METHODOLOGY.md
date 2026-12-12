# Methodology v0.1

## Selection and coverage

Use a prespecified Europe PMC query for open-access randomized-trial systematic reviews published since 2020. Record the exact query/date, exclusions and selection order. The first pilot is restricted to simple independent two-arm, binary-outcome analyses. Do not cherry-pick by suspected discrepancies. Screen at least five trials and >=80% accessible source trials; label inaccessible data explicitly. Baseline reproduction needs all reported trial cells, even if some source trials cannot be independently checked.

## Provenance and independence

Store only factual counts, source DOI/URL, table/row/page and retrieval date. Freeze reported rows. Match outcome, timepoint, arm, analysis population and report version before comparison. Extraction A and B run without access to each other's answers, and the skeptic receives the candidate and methods but not prior agents' conclusions. Save audit trails locally. Humans adjudicate disagreements.

## Calculator scope

The starter Python backend supports log risk ratio with inverse-variance fixed effects, or DerSimonian–Laird random effects, and two-sided normal confidence intervals. No continuity corrections: zero events, zero non-events, Mantel–Haenszel, Peto, REML, Hartung–Knapp, adjusted ratios, cluster, crossover, multi-arm dependencies and other models are unsupported. Never substitute the supported estimator for a paper's different estimator. The limited backend intentionally fails closed.

For each independent trial, with event counts a,c and denominators n1,n0:
log RR = log((a/n1)/(c/n0)); variance = 1/a - 1/n1 + 1/c - 1/n0. Fixed weights are reciprocal variances. DL uses Q and C from fixed weights, tau^2=max(0,(Q-(k-1))/C); random weights are 1/(variance+tau^2). The interval exponentiates the weighted log estimate plus/minus a normal critical value times sqrt(1/sum(weights)).

Before correction, require reproduction of all three published numbers (point, lower and upper) within the half-unit of the last reported decimal; exact boundary cases fail closed. Store displayed decimal precision as strings, including trailing zeroes. Check published significance explicitly if reported. If a reported endpoint rounds to the null and the actual significance is unknown, stop. No automatic flag if the corrected direction or significance is sensitive to rounding or reasonable analytic ambiguity. Statistical significance is not clinical importance.

S1 takes precedence over S2. S2 uses abs(corrected RR / reported-data RR - 1) > 0.10. S3 otherwise. Severity is computed on unrounded outputs, subject to human review.

## Benchmark design

The synthetic fixture tests are only software checks. The mandatory real benchmark requires 20 independently human-adjudicated clean meta-analyses; freeze complete source and reported rows with evidence. Plant errors reproducibly in copies, keep the key hidden from extraction agents, avoid invalid counts and record every mutation. If a planted case cannot reproduce its synthetic published baseline, report it separately and do not hide it from recall. The clean and planted runs must use the same gates.

Record all trial denominators, eligible and checked counts, clean candidate rate, clean machine-verified false-flag rate, planted recall (both candidate and machine-verified), and coverage. Report confidence intervals and uncertainty; a zero observed false-positive count does not prove zero risk. The owner approves the benchmark and the initial budget before real work. Do not use the benchmark to tune and report held-out accuracy on the same data; keep a subsequent independent validation set.

## Publication boundary

Private workspace is external to Git; do not attach sensitive files to issues, PRs, remote CI or logs. Owner manually reviews, contacts authors, waits the disclosure period, and approves any release. Publish no private email addresses or draft messages, and no correspondence without permission; describe responses accurately. Maintain an append-only correction history in published findings.
