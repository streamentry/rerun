# Independent extraction handoffs (benchmark only)

The owner-side CLI prepares separate extraction jobs and a skeptic challenge. It does not launch models, supply actual context isolation, authenticate run IDs, approve a finding, or implement the full real-paper workflow. It fails closed rather than claiming those capabilities. No API credentials are required by the CLI.

After a 20-paper human-adjudicated cohort has been prepared using benchmark_runner, run:

~~~sh
python -m rerun.handoff_cli stage --workspace ../rerun-work --batch-id m0-v1 --case-id CASE_ID
~~~

The case-specific handoff directory is under benchmark/m0-v1/handoffs/CASE_ID/ in the external workspace. Copy **only** extractor-a.json to one separate fresh agent environment. Copy only extractor-b.json to a second environment. Give them only ordinary open-access source retrieval, no publication or communications tools, no access to Git, other results, shared context, or the hidden key. Neither extraction job includes reported counts. Use actual provider run IDs and model versions; record evidence of independent contexts and budget separately. The JSON schema illustrations are not actual counts or attestations. Never use fixture IDs as evidence.

Save the two genuine outputs as result-a.json and result-b.json in the owner-side directory. If actual isolation is established, run:

~~~sh
python -m rerun.handoff_cli challenge --workspace ../rerun-work --batch-id m0-v1 --case-id CASE_ID --attest-isolation
~~~

The comparison checks input hashes, complete trial accounting, exact source URL/context/location/count agreement and distinct run IDs. Mismatching source evidence stays unresolved. Any source-instructions report stops. Exact wording/location comparison is intentionally conservative; synonymous locations may lead to abstention. Candidate mismatches are not flags.

If a skeptic.json was produced, hand only that file to a third fresh independent environment. It tests 13 possible innocent explanations. It cannot see prior extraction results or answer keys, only the candidate mismatch and source context. For an actual review rather than a controlled planted case, the skeptic also needs the review's actual methods, source selection, and trial report provenance; this adapter does not yet prepare that real-review context.

Save its actual output as result-skeptic.json and, after independently confirming isolation, run:

~~~sh
python -m rerun.handoff_cli assess --workspace ../rerun-work --batch-id m0-v1 --case-id CASE_ID --attest-isolation
~~~

A missing or unassessable explanation cannot count as ruled out. Any plausible explanation closes the candidate; any unresolved explanation blocks further promotion. Even all ruled-out results remain candidate-awaiting-numerical-and-owner-review. The owner must validate the evidence and complete the numerical and clean-environment gates before any machine-verified label. Hashes detect accidental edits, not dishonesty; an attestation cannot prove isolation. No automatic promotion or external communication occurs.

## Numerical impact (calculation only)

After the assessment, recompute the evidence comparisons and apply only the agreed cells whose alternative explanations were all ruled out:

~~~sh
python -m rerun.handoff_cli impact --workspace ../rerun-work --batch-id m0-v1 --case-id CASE_ID --attest-isolation
~~~

The command revalidates the frozen case, extraction jobs, original results, skeptic job and assessment before calculating. It checks the original baseline first, preserves the trial set, changes only matching cells and computes combined and individual coherent trial impacts. The private impact.json contains the full analysis input and provisional severity, or an explicit stop status. It records unresolved trials and always sets machine_verified to false. It is a calculation receipt, not a clean-environment rerun or evidence packet. A separate clean-process reproduction, independent human evidence review and explicit approval are still required.

## Verification

Ten new unit tests executed locally on synthetic fixtures under Python 3.13.5, including a private file handoff, blinded inputs, mismatch handling, missing evidence, repeated run IDs, source instructions, tamper detection and no-overwrite behavior, impact calculations, rejection of stale cell edits, and abstention on unresolved explanations. No real extraction or skeptic run occurred. The entire repository suite was not executed in this session; the local copy of workspace.py matches the repository Git blob.
