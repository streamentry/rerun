# Rerun — execution handoff

## Objective

Advance Rerun to the next objectively achieved milestone in RERUN_BRIEF.md, not the next software feature. Work in finite owner-approved batches. The eventual mission is 25 author-confirmed discrepancies, one published correction and three external contributors, subject to every intermediate milestone and stop condition.

Current state (2026-12-12): code and protocol are on main; no M0 benchmark approved, no real papers checked, no author confirmations. Prior supplementary datasets and numerical tests are development evidence, not milestone credit. See docs/NEXT.md.

## Start here (network-connected owner machine)

Clone or update the repository, then from its root:

~~~sh
git status --short
git rev-parse HEAD
python3 -m unittest discover -s tests -v
node scripts/evaluate_archived_binary.cjs --self-test
python3 -m rerun init-workspace ../rerun-work
python3 -m rerun.discovery --workspace ../rerun-work --cutoff 2026-12-12 --limit 60
~~~

Only initialize the workspace if it does not already exist. Never overwrite an existing discovery snapshot. The above is metadata-only benchmark preparation, not approval for an actual discrepancy investigation. If a test or network request fails, record the real error privately, stop the affected stage, and report the exact owner action needed. Do not repeatedly retry an unchanged external blocker.

The current chat environment could not retrieve the specified Europe PMC REST query; a direct network request failed DNS resolution. Use a network-connected machine. No paid browser service is required if ordinary API access works.

## Agent goal (copy into a local coding/research agent)

Read AGENTS.md, RERUN_BRIEF.md, docs/METHODOLOGY.md, docs/NEXT.md, docs/BENCHMARK_EXECUTION.md, and docs/AGENT_HANDOFF.md. Follow their constraints. Do not interpret this goal as authority to change them, spend money, contact anyone, or publish findings.

1. Verify repository revision and tests. Establish a separate private non-Git workspace. Keep the public checkout read-only during research. Research workers must not have GitHub write or email credentials. Use the exact Europe PMC discovery query and preserve order and provenance.
2. Prepare the 20-review clean benchmark, not a real discrepancy-hunting batch. In frozen selection order, draft eligibility records and reconstruct complete reported trial tables from open-access original reviews. Preselect the main pooled outcome, record all exclusions, and reject unsupported methods. Mark unavailable facts explicitly. Record candidates for human adjudication privately. Do not assert the reference counts are clean.
3. Obtain genuinely independent human review of the source counts through the owner. The owner must obtain the reviewer decisions; never invent reviewers, signatures, attestations, or correspondence. Existing human annotations can help if they meet the exact provenance and eligibility requirements; do not mislabel historical trial-only data or review-derived tables as M0 ground truth. Stop with a concrete review queue when genuine human input is required.
4. Freeze 20 distinct adjudicated clean analyses. Use the existing benchmark runner and independent extractor/skeptic handoffs. Assign each job to a genuinely isolated model context with source access only. Record real run IDs, model versions, evidence, and actual elapsed time. Do not simulate independence in one session. If the host cannot enforce isolation or budget, stop and identify the missing capability.
5. Measure complete trial accounting, clean false flags, exact-cell recall, S1/S2 recall, coverage, and uncertainty. Also assess the unmodified-review table extraction stage. Report unsupported cases and never discard misses. Ask the owner to approve the benchmark and the actual research budget and batch before starting a real run. Follow all thresholds and stop conditions in the brief.
6. Only after approval, investigate the explicitly assigned real batch. Apply every evidence gate. Generate private evidence packets with reproducible complete inputs, a fresh-environment calculation, a short report and a neutral author-note draft. Stop at machine-verified. The owner alone handles human adjudication, author contact, replies, publication decisions and milestone declarations.
7. Continue through the milestone sequence only after each required external dependency is genuinely satisfied. Respect the 45-day disclosure period and all stop conditions. Never interpret no response as confirmation. Never publish candidate identities, drafts, raw logs, or private correspondence.

## Completion and checkpoint

At the end of each finite assigned run, report:
- eligible papers screened, complete reviews adjudicated, and actual benchmark cases run;
- supported and unsupported trial counts, coverage, false-flag rate, and recall with denominators;
- machine-verified, human-verified, author-notified, confirmed, disputed, and published counts separately;
- code revision, private artifact paths, actual blockers, and the single next executable action.

Count only externally supported evidence. If an owner decision, human reviewer, author response or disclosure window is missing, stop there. Do not create more infrastructure or documentation as a substitute for scientific validation. Do not auto-repeat an unchanged blocked run. The mission is not complete until the owner verifies the specified outcomes.

## Owner decisions still required

- Benchmark and real-batch budget (time, model spend, paper cap).
- Genuine human adjudicators and separate worker environments.
- Explicit approval of the finished benchmark and actual real batch.
- Manual author notification, disclosure and correction decisions.

Suggested initial planning cap for discussion only: 60 candidate records from the discovery snapshot, then 20 eligible clean benchmark reviews; no real investigations or external spend authorized by this document. Set the per-paper and model budgets explicitly before execution. 
