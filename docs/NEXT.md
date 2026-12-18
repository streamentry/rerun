# M0 readiness — 2026-12-12

No real paper has been investigated; real-paper benchmark not run. Do not call this M0 achieved.

| Work | Status |
|---|---|
| IV fixed / DL random RR | Reference comparison documented |
| Common-effect MH RR, no correction | Reference comparison documented |
| Europe PMC discovery | Mock-tested; live connectivity verified 2026-12-18 (counts only, no snapshot saved): query hitCount 33189; first 66 rows scanned, 6 lacked a PMCID and are now counted in the snapshot's `skipped` field instead of dropped silently |
| Benchmark ground-truth sources | OSF files unavailable; trial-outcome dataset analyzed; MedSR-Bench supplementary review-level files partly accessible |
| Supplementary review-level structural screening | 29/40 readable; 12 records with 50 matching groups; 0 verified eligible reviews |
| Supplementary original-review triage | All 12 shortlisted records checked against likely published review abstracts; 4 partial mapped trial lists, 3 continuous main outcomes, 3 subgroup/secondary-only matches, 2 network analyses; 0 ready for M0 |
| Supplementary empirical validation | 135 complete trial-outcome records; correlated wrong model agreement quantified; see ARCHIVED_AGREEMENT.md |
| Blinded owner-side batch CLI | Implemented; 20 pairs, three mutation types, severity-aware scoring |
| Independent extraction and skeptic handoffs | Owner-operated benchmark CLI implemented; ten new synthetic tests passed; actual agent execution/isolation not available here |
| Evidence-bound numerical impact | Implemented for benchmark handoffs; calculation only, no status promotion |
| Human-adjudicated benchmark (20 papers) | Not started |
| Real batch, human review, author confirmation | Blocked on benchmark approval, independent runs and owner budget |

## Next real action

Obtain the public data files and a network-connected execution environment. Europe PMC REST and OSF file API requests were retried and were inaccessible; direct network requests in the local container failed DNS resolution. The SMART Safety article confirms its dataset characteristics, not the contents of the actual files. The Yun et al. GitHub dataset was accessible and analyzed, but it does not meet M0's meta-analysis-level eligibility. See BENCHMARK_SOURCES.md and ARCHIVED_AGREEMENT.md.

Owner initializes the private workspace and retrieves the prespecified Europe PMC candidate query in a network-connected environment, then screens and adjudicates 20 eligible clean reviews. The 12 MedSR structural leads have been triaged against candidate original reviews; none is ready to import as a complete clean benchmark. Prefer small, clearly specified, supported primary analyses with complete trial tables and open-access source reports. Do not replace the required sampling frame or select only convenient secondary outcomes. MEDSR_SCREENING.md gives an alternative supplementary lead inventory workflow and documents the unresolved eligibility checks. The Europe PMC formal selection frame is unchanged. The supplementary older-review or trial-only datasets do not replace the M0 cohort. Do not manufacture attestations or simulate independent runs. Follow BENCHMARK_EXECUTION.md and AGENT_HANDOFF.md.

## Remaining engineering

- Genuine agent execution with isolated contexts, source-only access and externally enforced budget; handoff CLI does not execute models or enforce isolation.
- Complete independent clean-environment reproduction and evidence-packet generation for actual findings; the current numerical gate is benchmark-only.
- Assess unmodified-review extraction, report uncertainty/coverage, and obtain independent held-out validation.
- Owner approves benchmark and budget before assigning real batches.

No website, outreach automation, additional check types or identifiable candidate data in Git before the relevant owner-approved milestones.
