# Rerun Design System (`DESIGN.md`)

> **Aesthetic Direction:** *Forensic Audit Terminal (CLI-First, Monochrome & Fail-Closed)* — high-signal, 5-glyph terminal summaries engineered so a human reviewer can audit any meta-analysis discrepancy or benchmark gate in under 15 minutes with zero epistemic inflation.

---

## 1. Surface Scope (Pre-M1 Hard Boundary)

- **Current UI surface:** Terminal CLI only (`python3 -m rerun ...`).
- **Hard stop:** No website, dashboard, or outreach UI may be built before the owner approves Milestone 1.
- **Presentation invariant:** Presentation never alters a research decision, severity label, exit code, or private artifact file.

---

## 2. Five-Glyph Terminal Icon Vocabulary (`rerun/presentation.py`)

Every `--format compact` output line begins with one of five unambiguous Unicode glyphs, with automatic ASCII/text fallback (`--format plain`) when the terminal cannot encode them:

| Key | Glyph | Semantic Meaning | Never Used For |
| :--- | :---: | :--- | :--- |
| `ok` | `✓` | Mechanical step completed (baseline reproduced, workspace created, cases prepared) | Implying a verified scientific error or milestone approval |
| `wait` | `○` | Unverified, pending human adjudication, or calculation-only state | Hiding open gates |
| `stop` | `⚠` | Blocker, failed baseline reproduction, or disabled real-batch guard | Softening a hard stop |
| `next` | `→` | Single concrete next CLI action for the owner | Multi-paragraph instructions |
| `data` | `▪` | Numeric metric, ratio (`n/d`), RR/CI summary, or artifact path | Unrounded decision logic (JSON stays authoritative) |

---

## 3. Output Modes & Copy Discipline

All owner-facing commands support `--format json | compact | plain`:
- **`compact`:** Icon-led 1-line-per-fact summary (`<glyph> <Label>: <Value>`). Numeric RR and CI values display to 8 significant digits; exact values remain in JSON.
- **`plain`:** Identical structure with glyphs omitted for logs, pipes, and non-UTF-8 terminals.
- **`json`:** Machine-readable default preserved for scripts and audits.

### Low-Text Rules
- **One line per fact:** `<Label>: <Value>` — no prose paragraphs in CLI output.
- **Explicit ratios & unknowns:** Always show `hits/total` denominators; render `None` rates literally as `Unknown`, never `0%`.
- **Neutral forensic tone:** State `"does not match the source"` — never attribute intent or wrongdoing.
- **Visible safety gates:** Every non-final step must explicitly surface its boundary (`Calculation only - not a verified finding`, `Real runs disabled; owner approval required`).
- **Sanitized output:** Strip all Unicode control characters (`unicodedata.category(c).startswith('C')`) before printing untrusted metadata.

---

## 4. Private Packet Readability (`report.md`, outside Git)

When real findings are generated in the private non-Git workspace:
- **Hard length cap:** ≤ 1 page per finding so owner review stays under 15 minutes.
- **Structure:** Reported vs. source 2×2 table → exact locations (DOI/URL/table/row) → baseline vs. corrected RR/CI → innocent explanations checked → remaining uncertainty.

---

## 5. Verification

- Run `python3 -m unittest discover -s tests -v && python3 scripts/check_public.py` after any CLI or presentation change.
- Verify both `compact` and `plain` outputs, control-character sanitization, and zero private/finding files tracked in Git.

## 6. Local status command

Use `python -m rerun status --workspace ../rerun-work` for an owner-only, read-only terminal summary; select a benchmark with `--batch-id`. Reuse the five-glyph vocabulary. Count artifact presence, never infer scientific verification from filenames or config values. Do not print paper identifiers, case identifiers, answer keys or evidence content. Keep all missing owner decisions visible and show one short suggested next action. This is a CLI view, not a website, new research check, or approval mechanism.

## 7. Failure views

Compact/plain input and operational errors use two lines: `⚠ Stopped: reason` and `→ Next: action` (plain omits glyphs). Keep diagnostics on stderr, preserve failure exit codes, and use fixed safe reasons instead of private paths or arbitrary exception strings. Known protocol stops must remain explicit. Unexpected programming errors must still fail rather than be hidden.
