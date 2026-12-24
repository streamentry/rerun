# M0 readiness — updated 2026-12-19

No real paper has been investigated; real-paper benchmark not run. Do not call this M0 achieved.

| Work | Status |
|---|---|
| IV fixed / DL random RR | Reference comparison documented, including BCG, near-zero and zero heterogeneity. RevMan "M-H, Random" is a different, unsupported estimator |
| Common-effect MH RR, no correction | Reference comparison documented |
| Europe PMC discovery | Mock-tested; live connectivity verified 2026-12-18 (counts only, no snapshot saved): query hitCount 33189; first 66 rows scanned, 6 lacked a PMCID and are now counted in the snapshot's `skipped` field instead of dropped silently |
| Benchmark ground-truth sources | OSF files unavailable; trial-outcome dataset analyzed; MedSR-Bench supplementary review-level files partly accessible |
| Supplementary review-level structural screening | 29/40 readable; 12 records with 50 matching groups; 0 verified eligible reviews |
| Supplementary original-review triage | All 12 shortlisted records checked against likely published review abstracts; 4 partial mapped trial lists, 3 continuous main outcomes, 3 subgroup/secondary-only matches, 2 network analyses; 0 ready for M0 |
| Supplementary empirical validation | 135 complete trial-outcome records; correlated wrong model agreement quantified; see ARCHIVED_AGREEMENT.md |
| Blinded owner-side batch CLI | Implemented; 20 pairs, three mutation types, severity-aware scoring, exact binomial intervals on each rate (trial clustering not modelled) |
| Independent extraction and skeptic handoffs | Owner-operated benchmark CLI implemented; ten new synthetic tests passed; actual agent execution/isolation not available here |
| Evidence-bound numerical impact | Implemented for benchmark handoffs; calculation only, no status promotion |
| Human-adjudicated benchmark (20 papers) | Not started |
| Real batch, human review, author confirmation | Blocked on benchmark approval, independent runs and owner budget |

## Next real action

Status on 2026-12-19: the owner reported on 2026-12-18 that they had initialized the private workspace outside every Git repository and saved the frozen discovery snapshot (cutoff 2026-12-12, limit 60): 60 candidates, 6 rows skipped for having no PMCID. These counts match the earlier counts-only live check. The snapshot itself, and every candidate identifier, stays in the private workspace only. The network blocker recorded in earlier versions of this file no longer applies on the owner's machine; BENCHMARK_SOURCES.md and ARCHIVED_AGREEMENT.md keep their original dated observations.

The next action is human-only: the owner screens the saved candidates in frozen order and adjudicates 20 eligible clean reviews, following BENCHMARK_EXECUTION.md and AGENT_HANDOFF.md. Agents must not read, copy or summarize the private snapshot. Do not replace the Europe PMC sampling frame, select only convenient secondary outcomes, manufacture attestations or simulate independent runs. The 12 MedSR structural leads remain supplementary (none ready to import, see MEDSR_SCREENING.md); older-review or trial-only datasets do not replace the M0 cohort. Prefer small, clearly specified, supported primary analyses with complete trial tables and open-access source reports.

## Open owner decision: rows without a PMCID

- **Decision needed:** keep excluding Europe PMC rows that have no PMCID (now counted in the snapshot's `skipped` field), or resolve them through their PMID before screening.
- **Evidence:** REFERENCE_VALIDATION.md (live check, 6 of 66 scanned rows); the saved snapshot shows the same 6 skips.
- **Recommended default:** keep excluding them and report the skipped count in the screening record, so the frozen frame stays simple and the exclusion is visible. Resolution through the PMID would change the sampling frame and should be decided before screening starts, not after.
- **If deferred:** the code keeps the current rule (exclude and count). Screening can proceed under that rule.
- **Action:** none to accept the default. To change it, record the decision here and ask for PMID-based resolution as a separate, tested change before screening.

## Remaining engineering

- Genuine agent execution with isolated contexts, source-only access and externally enforced budget; handoff CLI does not execute models or enforce isolation.
- Complete independent clean-environment reproduction and evidence-packet generation for actual findings; the current numerical gate is benchmark-only.
- Assess unmodified-review extraction, report uncertainty/coverage, and obtain independent held-out validation.
- Owner approves benchmark and budget before assigning real batches.

No website, outreach automation, additional check types or identifiable candidate data in Git before the relevant owner-approved milestones.
