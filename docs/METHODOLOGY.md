# Methodology v0.2

## Selection and coverage

Use a prespecified Europe PMC query for open-access randomized-trial systematic reviews published since 2020. Record the exact query/date, exclusions and selection order. The first pilot is restricted to simple independent two-arm, binary-outcome analyses. Do not cherry-pick by suspected discrepancies. Screen at least five trials and >=80% accessible source trials; label inaccessible data explicitly. Baseline reproduction needs all reported trial cells, even if some source trials cannot be independently checked.

## Provenance and independence

Store only factual counts, source DOI/URL, table/row/page and retrieval date. Freeze reported rows. Match outcome, timepoint, arm, analysis population and report version before comparison. Extraction A and B run without access to each other's answers, and the skeptic receives the candidate and methods but not prior agents' conclusions. Save audit trails locally. Humans adjudicate disagreements.

## Calculator scope

The Python backend supports inverse-variance common-effect and DerSimonian–Laird random-effects log RR with positive cells, plus common-effect Mantel–Haenszel RR without continuity correction (some single-zero cells). Two-sided normal intervals only. Double-zero and double-all-event strata, degenerate pooled MH estimates, continuity corrections, Peto, REML, Hartung–Knapp, adjusted ratios, cluster, crossover and dependent multi-arm data remain unsupported. Never substitute the supported estimator for a paper's different estimator. The limited backend intentionally fails closed.

Read the method from the paper, not from a matching result. RevMan's "Mantel-Haenszel random-effects" ("M-H, Random") is unsupported: it takes Q around the Mantel-Haenszel estimate, so it is not `iv_dl_rr`, even though both often agree at two decimals. RevMan added REML in 2025 and made it the default, so "RevMan, random effects" alone does not establish DL. In either case record the analysis as unsupported. See REFERENCE_VALIDATION.md.

For each independent trial, with event counts a,c and denominators n1,n0:
log RR = log((a/n1)/(c/n0)); variance = 1/a - 1/n1 + 1/c - 1/n0. Fixed weights are reciprocal variances. DL uses Q and C from fixed weights, tau^2=max(0,(Q-(k-1))/C); random weights are 1/(variance+tau^2). The interval exponentiates the weighted log estimate plus/minus a normal critical value times sqrt(1/sum(weights)).

For MH let n,m be arm totals and a,c events. Sum R = a*m/(n+m), S = c*n/(n+m) across strata; RR = R/S. The log variance is the sum of (n*m*(a+c)-a*c*(n+m))/(n+m)^2 divided by R*S. Require explicit confirmation of no continuity correction. The standard BCG example matches the published metafor reference to four decimals: https://wviechtb.github.io/metafor/reference/rma.mh.html. A statsmodels comparison also checks the pooled point estimate. These reference checks do not validate every boundary or implementation convention.

Before correction, require reproduction of all three published numbers (point, lower and upper) within the half-unit of the last reported decimal; exact boundary cases fail closed. Store displayed decimal precision as strings, including trailing zeroes. Check published significance explicitly if reported. If a reported endpoint rounds to the null and the actual significance is unknown, stop. No automatic flag if the corrected direction or significance is sensitive to rounding or reasonable analytic ambiguity. Statistical significance is not clinical importance.

`provisional_severity` compares unrounded values, so an RR that moves from 0.997 to 1.003 is classed S1 even when both display as 1.00. When a correction changes the pooled result, `boundary_sensitive` lists each baseline or corrected value (`rr`, `lower`, `upper`) that is indistinguishable from 1 at the precision the review published for it; an exact half unit counts as indistinguishable. A nonempty list means direction or significance is sensitive to rounding: send it to the owner, do not promote it automatically. The severity definition itself is unchanged, and an empty list does not rule out other analytic ambiguity.

S1 takes precedence over S2. S2 uses abs(corrected RR / reported-data RR - 1) > 0.10. S3 otherwise. Severity is computed on unrounded outputs, subject to human review.

## Benchmark design

The synthetic fixture tests are only software checks. The mandatory real benchmark requires 20 independently human-adjudicated clean meta-analyses; freeze complete source and reported rows with evidence. Plant errors reproducibly in copies, keep the key hidden from extraction agents, avoid invalid counts and record every mutation. If a planted case cannot reproduce its synthetic published baseline, report it separately and do not hide it from recall. The clean and planted runs must use the same gates.

Record all trial denominators, eligible and checked counts, clean candidate rate, clean machine-verified false-flag rate, planted recall (both candidate and machine-verified), and coverage. Report confidence intervals and uncertainty; a zero observed false-positive count does not prove zero risk. The owner approves the benchmark and the initial budget before real work. Do not use the benchmark to tune and report held-out accuracy on the same data; keep a subsequent independent validation set.

## Publication boundary

Private workspace is external to Git; do not attach sensitive files to issues, PRs, remote CI or logs. Owner manually reviews, contacts authors, waits the disclosure period, and approves any release. Publish no private email addresses or draft messages, and no correspondence without permission; describe responses accurately. Maintain an append-only correction history in published findings.
