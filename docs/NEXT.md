# Next work (M0 only)

Status: bootstrap. No real benchmark or paper investigation has been run.

1. Cross-check the calculator against a separately implemented statistical package on synthetic data; expand tests for significance and rounding boundaries.
2. Implement deterministic Europe PMC discovery with a recorded query and manual eligibility checks; persist all paper metadata only in the external workspace.
3. Add Mantel–Haenszel and explicitly specified zero-cell methods only with independent numerical reference tests. Until then, reject such papers; measure unsupported-method coverage.
4. Implement isolated extraction and skeptic runs with separate contexts, evidence schemas, resource caps and explicit owner-controlled assignments. Never pass prior extraction results to a second extractor.
5. Implement benchmark mutation generation and a blinded scoring harness. Human-adjudicate 20 clean analyses before measuring real extraction performance.
6. Obtain owner approval; perform the first capped real batch, then seek author confirmation manually.

Do not build a website, automated outreach, or additional check types before M1. Do not describe any synthetic result as a real finding.
