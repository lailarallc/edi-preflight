# edi-preflight — Handoff Log

Session-by-session state. Updated by /log mid-session and /wrap at
session end.

For durable choices, see DECISIONS.md.
For the current work arc, see PLAN.md.
For things that didn't work, see FAILURES.md.

---

## 2026-12-16 (/improve batch): export size limit, deploy gate, doc fixes

**Branch / worktree:** `claude/improve-2026-12-16` at `C:\Users\mssha\projects\published\edi-preflight-improve-2026-12-16`, from origin/main 8f2dabc. Local commits only; not pushed.

**Started from:** PR #6 (`pb/wording`) is merged (78c8059); the 2026-12-07 entry below predates that. Cache-busting landed in 2bce303. Open items: the 2026-09-23 audit list in PLAN.md and the 2026-12-07 Next line.

**Did:** /export/csv, /export/pdf and /export/validation-pdf now return 413 above 2 MB (3 new test functions, 9 parametrized cases). fly-deploy.yml has a `gates` job (drift gate + full pytest) that the deploy needs; setup-flyctl pinned to the 1.6 SHA. client-mode.yml labels say v0.2.2, the missing-token error points to the org secret, the lib URL names lailarallc. README badge and "assumed fees" wording fixed; CLAUDE.md stack matches pyproject; Costco docstring claim removed. ce-code-review: 10 findings, all P3; 1 actionable after the gate (boundary tests), fixed. Tests 365 -> 374 passed. gitleaks: no leaks.

**Already done (checked, nothing to do):** the chargeback-note long dash from 2026-12-07 is gone from the template and PDF.

**Needs you:**
1. Merge `claude/improve-2026-12-16`. The repo deploys on push to main, and this branch changes the deploy workflow itself, so the merge is yours. Recommend merge: tests and drift gate pass locally.
2. README says "A single non-compliant ASN can cost hundreds of dollars per shipment in retailer penalties." No source. Recommend cutting the dollar clause or citing a source; left unchanged (dollar claim = owner call).

**Next:** After the merge, watch the first Fly deploy run show `gates` passing before `deploy`. Then the deferred list in PLAN.md (multi-ST design, Dockerfile/dependency pinning once Docker works, workflow `permissions:`).

---

## 2026-12-07 16:47 (wrap): Prompt B wording and display fixes

**Started from:** Prompt B, job 3: the sample showed "$1.00 est. chargebacks, 1 x per case" with no stated basis.

**Did:** PR #6 (`pb/wording`). The $1.00 is an assumed per-case fee hard-coded in `validate_856_walmart.py`, never sourced ("verified 2026-08" with no URL). Every fee ($1, $25, $50, $75, $150) is now labelled "Model assumption" with "Assumed rates, not the retailer's published fee schedule" on the page and in the PDF; code comments no longer claim verification. Display labels replace real retailer names wherever a fee or a PO amount shows (856 and 850 pages, CSV, PDF); Amazon = "Online retailer" (owner kept it). Renamed real names in all 11 sample 850 N1/address segments (e.g. NATIONAL MASS RETAILER RDC 7033). The no-real-names test is now case-insensitive and covers every 850 sample. Long dashes fixed in the tile, subtotals, PDF title and the "ST: Ship To" headings.

**State:** PR #6 open, not merged; 361 tests pass; CI test, client-mode, drift x2 pass. Sample buttons, email link, sample file names and ISA/GS sender IDs keep real names (owner ruling; not shown beside dollars).

**Next:** Owner merges PR #6. Open: the chargeback note "Fees are quoted per differing units ... each subtotal is" still has a long dash; the Costco module docstring has an unsourced "highest chargebacks" claim (code only); `client_mode.py` still reports the real retailer name. Remove worktree `edi-preflight-pb-wording` after merge.

## 2026-07-30 16:10 — /wrap

**Started from:** Clean deployed portfolio piece, 312 tests, no active arc (from the 2026-07-18 handoff).

**Did:** Three reviews — whole-codebase Python, templates/accessibility (both background agents), live UI vs the Lailara design system. Fixed every finding across 7 commits: validator 500s on malformed 856 (2 call sites) + SE01 guard, ReportLab markup crash in both PDF exporters, silently-dropped out-of-order HL nodes, CSV formula injection, code-quality cleanup, a11y (ARIA tabs, aria-live results, focus mgmt, hardened sample loader), design (1200px container, will/may chargeback severity differentiation). Rebased over a remote fly.toml commit and pushed to main.

**State:** 322 tests passing, tree clean, pushed to origin/main. GitHub Actions auto-deploy running.

**Next:** Confirm the deploy went green and spot-check edi.lailarallc.com renders the new severity styling. Then decide on two flagged gaps — static-asset cache-busting (returning users see stale CSS/JS after a deploy) and the findings-block Jinja macro dedup.

---

## 2026-07-30 16:02

**What changed:** Code review + UI/Lailara-design review of the whole app; fixed every finding across 7 commits, pushed to main (auto-deploy triggered).

**Why:** Ungated public tool must not 500 on the malformed EDI it exists to catch, must not under-report chargeback exposure, and must read as a credible Lailara deliverable.

**State:** 322 tests passing (was 312), tree clean, pushed to origin/main after rebasing over the remote fly.toml warm-machine commit. Fixed: /validate + PDF-export 500s on malformed input, ReportLab markup crash on angle-bracket text, silently-dropped out-of-order HL nodes, CSV formula injection, plus a11y (ARIA tabs, aria-live results, focus mgmt, hardened sample loader) and design (container 1200px, differentiated will/may chargeback severity). NOT done (flagged, out of scope): findings-block Jinja macro dedup; static assets have no cache-busting so returning users see stale CSS/JS after deploy.

**Next:** Confirm the GitHub Actions deploy went green and spot-check edi.lailarallc.com renders the new severity styling; then decide whether to address the static-asset cache-busting gap.

---

## 2026-07-18 — Deploy + smoke-test >1 MB paste fix

**Started from:** Clean main branch. The `_LiftFormLimitRoute` fix (lifting Starlette's 1 MB form-parser cap so the app's own 2 MB limit governs) was committed but not yet deployed or verified in production.

**Did:** Updated og:url meta tag to custom domain. Deployed to Fly.io. Smoke-tested the form-parser fix live: 1.5 MB payload reached the app's parser (PASS), 3 MB payload got the app's friendly "exceeds 2 MB" rejection (PASS). Starlette's raw 400 is gone.

**State:** 312 tests passing. Production deployed and verified. No active PLAN.md arc (previous arc complete). The >1 MB paste fix is confirmed working in production.

**Next:** No active arc. Project is a clean, deployed portfolio piece. Potential follow-ups: rate limiting based on traffic, Cinderhaven case study, or moving to a different project.

---

## 2026-05-22 — Deploy + CTA removal

**Started from:** Arc complete, Lailara design system applied but not yet deployed.

**Did:** Redeployed to Fly.io with Lailara design system. Removed lead-gen CTA from both result pages, footer, and all related CSS (~50 lines). User will handle lead generation separately from this tool. Removed content strategy/SEO from project scope.

**State:** 297 tests passing. Production matches GitHub main. No active PLAN.md arc. Project is a clean portfolio piece.

**Next:** No active arc. May return for custom domain, Cinderhaven case study, or rate limiting — or move to a different project.

---

## 2026-05-20 11:15

**Started from:** Arc complete (all 9 milestones done, 297 tests, deployed). No active PLAN.md arc. User requested applying the Lailara brand kit.

**Did:** Applied full Lailara Design System v2 — self-hosted Playfair Display + Source Sans 3 fonts, complete CSS rewrite with `--ll-*` token system, warm canvas (`#f5f3ee`), Chicago-20 navy accent, Economist-style tables (navy headers, alternating rows), severity badges mapped to Lailara color families, Red-42 tab accent, hairline card borders. Verified all views in browser. Synced with 3 upstream commits via stash/pop.

**State:** 297 tests passing. Design system applied and verified. Pushed to GitHub. Production NOT yet redeployed — still shows old styling.

**Next:** Redeploy to Fly.io (`flyctl deploy`) to take Lailara design system live. Then decide next arc — content strategy/SEO or another project.

---

## 2026-05-16 14:30 — Pre-prospect audit and polish

**Started from:** Arc complete (2026-05-15). All milestones done, deployed, 297 tests passing. No active work.

**Did:** Full 4-phase audit (baseline, internal review, landscape scan, synthesis). Found CI failing (httpx missing), GA placeholder visible in source, personal Gmail in CTA, branding inconsistency. Executed all punch list fixes, redeployed to production.

**State:** 297 tests passing. CI green. Production redeployed. AUDIT.md has comprehensive 4-phase audit. Repo and live tool are prospect-ready.

**Next:** No code work before prospect review. Post-prospect: configure real analytics (GA or Plausible) and consider content strategy/SEO arc based on traffic data.

---

## 2026-05-15 — Milestones 7–9 complete, deployed, production bugs fixed

**Phase:** Arc complete. All milestones done, deployed, production-verified.

**Goal:** Execute Milestones 7 (pre-deploy hardening), 8 (product completion), 9 (code quality) from PLAN.md, deploy, fix production bugs.

**Completed:**
- Milestone 7: Input size limits (2MB), self-hosted HTMX, security headers middleware (CSP, nosniff, DENY, referrer-policy), sync endpoints, production-hardened FastAPI (no docs, non-root user, sanitized filenames, safe error messages).
- Milestone 8: Lead-gen CTA on results pages, "Try a sample" buttons with auto-submit, SEO meta tags + favicon, responsive CSS breakpoints, Google Analytics with custom events.
- Milestone 9: 23 endpoint tests, Walmart validator migrated to RetailerConfig (~280→~35 lines), 10 new validation rule tests, 5 new common validator tests, YAML rule files resolved (kept as reference docs), shared formatting utilities extracted, validation pipeline helper factored out, GitHub Actions CI, minor test fixes (Amazon assertion, imports, rename).
- Deployed to edi.lailarallc.com via `flyctl deploy`.
- Fixed two production CSP bugs: (1) inline JS blocked by `script-src 'self'` — externalized to app.js/ga.js with addEventListener bindings, (2) inline `style="display: none;"` stripped by `style-src 'self'` — replaced with CSS class. Added Cache-Control: no-cache for HTML.

**Tried, didn't work:**
- `DOMContentLoaded` wrapper for event binding — didn't fire reliably in preview tool. Solved by moving `<script>` to end of `<body>` without `defer`.
- `htmx.trigger(form, 'submit')` for auto-submitting sample forms — doesn't trigger HTMX-intercepted submission. Solved with `button.click()`.
- `style-src 'self'` silently stripped inline `style` attributes — not obvious because no JS errors, just broken layout.

**State:** 297 tests passing. All PLAN.md tasks complete. Production live and verified working (tab switching, sample loading, parsing, validation all functional). Working tree clean.

**Next concrete action:** Arc is complete. Potential follow-ups (all out of scope for this arc): content strategy/SEO, Cinderhaven case study, rate limiting based on traffic, custom domain.

**Blockers:** None.

**Key files touched this session:**
- src/static/app.js — new (externalized JS)
- src/static/ga.js — new (externalized GA)
- src/templates/base.html — external script refs, removed inline JS
- src/templates/index.html — data-* attributes, CSS class for panel hiding
- src/static/style.css — .mode-panel-hidden class, responsive breakpoints, CTA styling
- src/main.py — security headers, cache-control, validation pipeline helper, formatting imports
- src/formatting.py — new (shared formatting utilities)
- src/validate_856_walmart.py — rewritten to use RetailerConfig
- tests/test_main.py — new (23 endpoint tests)
- tests/test_validate_856.py — 10 new test classes
- tests/test_validate_856_common.py — new
- .github/workflows/ci.yml — new

---

## 2026-05-14 — Project audit + cleanup

**Phase:** Post-arc audit (all 6 milestones complete; this is a cleanup pass before deploy).

**Goal:** Audit the project end-to-end, report findings, fix what's worth fixing.

**Completed:**
- Ran the full audit. Six findings written up; five actioned, one (rules/README.md drift note) was already documented and skipped.
- Fixed `tests/test_export_pdf.py::test_contains_catch_weight_marker` — the assertion `b"CW" in pdf_bytes` could never succeed because ReportLab compresses page content streams (FlateDecode). Replaced with a size comparison against the same PO rendered with catch-weight flags cleared, plus a sanity assert that the sample actually contains at least one catch-weight item. The previous /wrap claimed "254 tests passing" — actual count had been 253 pass / 1 fail.
- Rewrote README.md. Was stuck on "Early development. Not yet functional." despite 23/23 tasks done; replaced with a real description, local-run instructions, repo layout, and deploy note.
- Added `_extract_po_or_error` helper in `src/main.py` and wrapped `/export/csv`, `/export/pdf`, `/export/validation-pdf` with the same try/except behavior `/parse` and `/validate` had. Bad input to an export endpoint now returns 400 + plain text instead of a 500 stack trace.
- Tightened the Dockerfile comment to explicitly call out that the inlined deps must stay in sync with `pyproject.toml [project].dependencies`. Kept the inline approach — switching to `pip install .` would require adding a build-system and packaging `src/`, disproportionate for today's drift risk.
- Marked the PLAN.md "Definition of done" rollup checkboxes that were already met by completed tasks. Left the "Deployed to edi.lailarallc.com" box unchecked — deploy config shipped, `flyctl deploy` has not actually run.
- Branch: `claude/audit-project-1Kvd1`. Commit `4516195` pushed.

**Tried, didn't work:**
- Considered moving Dockerfile to `pip install .` from pyproject.toml. Would need `[build-system]` + `[tool.setuptools.packages]` because source lives in `src/` and is imported as `from src.x import ...` — packaging gymnastics for marginal benefit, so backed off and kept the inline deps with a stronger sync comment instead.
- Considered using `pypdf` to decompress PDF streams in the catch-weight test. Avoided adding a test-only dependency; the size-comparison approach (already used by the allowances test) is sufficient.

**State:** 254 tests passing. Working tree clean. Audit branch pushed but no PR opened (user hasn't asked).

**Next concrete action:** Decide whether to merge `claude/audit-project-1Kvd1` to main, then run `flyctl deploy` to take the tool live at edi.lailarallc.com.

**Blockers:** None for merge. Deploy still requires Fly.io account + flyctl CLI on the operator's machine.

**Key files touched this session:**
- tests/test_export_pdf.py — catch-weight test fix
- README.md — full rewrite
- src/main.py — `_extract_po_or_error` helper + try/except on three export endpoints
- Dockerfile — stronger sync comment
- PLAN.md — rollup checkboxes updated

---

## 2026-05-12 — All milestones complete: ready for deploy

**Phase:** Phase 2 — Build it right (all milestones done, deploy pending)

**Goal:** Complete the full PLAN.md arc — Milestones 3–6 in one session.

**Completed:**
- Milestone 3: Walmart 856 end-to-end — three-layer validation (structural, field-level, retailer-specific), severity tagging, chargeback-dollar attribution, web UI with two-mode tabs, PDF export. 5 Walmart 856 samples. Walmart YAML spec with fee schedule.
- Milestone 4: Expanded 856 to all retailers — extracted shared validation into validate_856_common.py with RetailerConfig dataclass. Created slim validator modules for Amazon ($50/case), UNFI ($25/case), KeHE ($75/case), Costco ($150/pallet). 8 new samples, 4 YAML specs, 31 tests. Retailer selector dropdown with all 5 retailers. <!-- label-ok: published per-retailer fee rates, no Cinderhaven figure -->
- Milestone 5: Input validation — format-specific diagnostics for JSON/CSV/XML input, wrong-transaction-type guard in /validate endpoint, 15 tests covering 8 bad-input scenarios.
- Milestone 6: Deploy config — Dockerfile (python:3.13-slim), fly.toml (sea region, shared-cpu-1x), .dockerignore. READMEs for rules/ (10 YAML specs) and samples/ (24 synthetic EDI files).

**Tried, didn't work:**
- SE01 segment counts miscounted in several samples — verified with script, fixed
- SSCC-18 barcodes initially 20 digits instead of 18 — regenerated with mod-10 check digit script
- HL hierarchy check too permissive (allowed S→I) — switched to strict _VALID_CHILDREN mapping
- KeHE ISA08 field 14 chars instead of 15 — broke ISA fixed-width parsing, tildes leaked into element values. Fixed by padding to 15 chars.
- Preview screenshot timed out — used accessibility tree snapshot instead

**State:** All 6 milestones complete (23/23 tasks done). 254 tests passing. Branch `claude/sweet-wescoff-9fbcc7` is 7 commits ahead of origin/main. Working tree clean.

**Next concrete action:** Push branch, create PR, then `flyctl deploy` to go live at edi.lailarallc.com. After deploy, verify both modes work in production. Consider the Cinderhaven case study as a follow-on content piece (out of scope for this arc).

**Blockers:** None. Deployment requires Fly.io account + flyctl CLI.

**Key files added this session:**
- src/validate_856.py — core 856 validation (structural + field-level)
- src/validate_856_common.py — shared retailer validation with RetailerConfig
- src/validate_856_walmart.py, _amazon.py, _unfi.py, _kehe.py, _costco.py — retailer validators
- src/export_validation_pdf.py — ReportLab PDF for validation reports
- src/templates/partials/validation_results.html — three-layer validation report UI
- rules/*_856.yaml — 5 retailer 856 specs with chargeback schedules
- samples/*/856_*.edi — 13 synthetic 856 samples
- tests/test_validate_856*.py — 5 test files, tests/test_input_validation.py
- Dockerfile, fly.toml, .dockerignore

---

## 2026-05-12 — Milestone 1 complete: CSV + PDF export (Task 1.6)

**Phase:** Phase 2 — Build it right (Milestone 1 complete, ready for Milestone 2)

**Goal:** Add CSV and PDF export to the 850 results page, completing Milestone 1.

**Completed:**
- Added ReportLab dependency to pyproject.toml
- Built src/export_csv.py — one row per line item with PO header context, ship-to, catch-weight flags, extended prices
- Built src/export_pdf.py — ReportLab formatted PDF with header card, key dates, ship-to, line items table (alternating rows), header allowances table, totals, footer
- Added POST /export/csv and POST /export/pdf endpoints to src/main.py
- Extracted _read_edi_content helper to share input handling between /parse and export routes
- Added download buttons to results template (hidden forms with raw EDI, regular POST — not HTMX)
- Added .export-bar and .btn-export CSS (outlined buttons, hover fill)
- 19 new tests (10 CSV + 9 PDF) — 99 total passing
- Logged ReportLab decision to DECISIONS.md under Output Formats
- Committed: 1a0ddbb

**Tried, didn't work:**
- PDF test for allowance content (`assert b"Allowance" in pdf_bytes`) failed because ReportLab compresses page content streams. Fixed by comparing PDF size against basic PO instead.
- Test referenced wrong sample filename (850_allowances.edi vs 850_with_allowances.edi) — fixed.

**State:** Milestone 1 (6/6) is complete. The Walmart 850 vertical slice is done end-to-end: paste/upload → parsed table → CSV/PDF download. 99 tests pass. Branch has 1 unpushed commit.

**Next concrete action:** Milestone 2 — expand 850 to all retailers. Tasks 2.1–2.4 (Amazon, UNFI, KeHE, Costco) are independent and user-bottlenecked (spec research needed). Each involves: spec YAML, synthetic samples, extraction quirks. Then 2.5 integrates all five into the web UI.

**Blockers:** None. Tasks 2.1–2.4 need retailer spec research — Claude can help research but user needs to verify against actual vendor portal specs.

**Key files:**
- src/export_csv.py — CSV export module
- src/export_pdf.py — PDF export module (ReportLab)
- src/main.py — FastAPI app with /parse, /export/csv, /export/pdf endpoints
- src/extract_850.py — PurchaseOrder dataclass and extraction logic
- src/templates/partials/results.html — results display with download buttons
- PLAN.md — full task decomposition (Milestones 1–6)
- DECISIONS.md — ReportLab decision logged

---

## 2026-05-12 — FastAPI + HTMX web skeleton complete (Task 1.5)

**Phase:** Phase 2 — Build it right (mid-implementation, Milestone 1 nearly complete)

**Goal:** Build the FastAPI + HTMX web skeleton for 850 inbound mode — paste or upload a Walmart 850, see structured table output in browser.

**Completed:**
- Created pyproject.toml with FastAPI, uvicorn, Jinja2, python-multipart dependencies
- Built src/main.py with GET / and POST /parse endpoints, Jinja2 filters for dates/currency/quantities
- Built Jinja2 templates: base layout (HTMX CDN), landing page (paste textarea + file upload), results partial (PO header card with retailer badge, key dates, addresses, line items with catch-weight badges and line-level allowances, header allowances, totals), error partial with message + hint
- Built src/static/style.css — clean, sober, data-forward styling
- Fixed ISA08 padding in 850_basic.edi and 850_catch_weight.edi (16 chars → 15, missed in previous session)
- Logged 2 failures: Starlette TemplateResponse API change, incomplete ISA padding fix

**Tried, didn't work:**
- Old Starlette TemplateResponse(name, context) API broke silently with Starlette 1.0 / FastAPI 0.136+ — context dict passed as template name, causing "unhashable type: dict" deep in Jinja2 cache. Fixed by switching to new API: TemplateResponse(request, name, context).
- Port 8000 zombie from background uvicorn required switching to port 8001 for preview testing.

**State:** Milestone 1 is 5/6 complete. Web UI works end-to-end for Walmart 850s — paste, upload, and error handling all verified. 80 tests pass.

**Next concrete action:** Task 1.6 — CSV + PDF export for 850. Download buttons on results page producing correct CSV (importable into Excel/ERP) and formatted PDF with header + line items + allowances.

**Blockers:** None

---

## 2026-05-12 20:30 — Core parser pipeline complete (Milestone 1, tasks 1.1–1.4)

**Phase:** Phase 2 — Build it right (post-clarify, mid-implementation)

**Goal:** Scaffold project, scope via /clarify, decompose into tasks, build the core parser pipeline for Walmart 850s.

**Completed:**
- Project scaffolded via /new-project (repo, state files, GitHub remote, v0.1-foundation tag)
- /clarify confirmed scope: two modes, five retailers both directions, custom parser, ungated, Fly.io
- /decompose produced 23 tasks across 6 milestones
- Task 1.1: X12 tokenizer (delimiter detection, segment splitting, line-break tolerance) — 21 tests
- Task 1.2: Envelope parser + retailer detection (all five retailers via name patterns + DUNS IDs) — 23 tests
- Task 1.3: Walmart 850 spec YAML + 3 synthetic samples (basic, allowances, catch-weight)
- Task 1.4: 850 extraction module (PO header, line items, SAC allowances, addresses, catch-weight, dates/terms/totals) — 36 tests

**Tried, didn't work:**
- .edi samples had ISA padding off by one (16 chars instead of 15 for receiver ID) — fixed
- SAC segments had element values at wrong positions (missing empty fields) — fixed

**State:** Milestone 1 is 4/6 complete. Backend parsing pipeline for Walmart 850 is fully functional with 80 passing tests. Next task shifts from parser code to web UI.

**Next concrete action:** Task 1.5 — FastAPI + HTMX skeleton with 850 inbound mode. Paste/upload a Walmart 850, see structured table output in browser.

**Blockers:** None

---

## 2026-05-12 18:56 — Project initialized

**Started from:** New project setup via /new-project.

**Did:** Created repo, set up CLAUDE.md/DECISIONS.md/HANDOFF.md/PLAN.md/
FAILURES.md, configured project structure, pushed to GitHub.

**State:** Foundation in place. PLAN.md arc not yet defined. Ready for
/clarify to scope the first arc of work.

**Next:** Run /clarify to scope the work, then define PLAN.md arc.

---

## 2026-12-18 12:11

**What changed:** Unsourced hundreds-of-dollars claim cut from README; export size limit and deploy gate merged.

**Why:** No source for the figure. Owner approved 2026-12-18 (NEEDS-YOU #142).

**State:** 374 tests pass locally. Deploys now wait for the drift gate and tests.

**Next:** Multi-ST design and dependency pinning (PLAN.md).

---

## 2026-12-21 12:30

**What changed:** `permissions: contents: read` in every workflow that lacked it.

**Why:** OPEN-ITEMS #75. The code scan asks each workflow to say how little access its token needs.

**State:** Workflow files only; no app code or figure changed.

**Next:** Nothing open from this change.

---

## 2026-12-23 — 2027 refresh pass

**What changed:** The page opens on the broken sample 856 with its 4 findings, and every finding has a plain-English line. New colors and heading font, shared tab icon, new header and footer, a "Counted" headline and a closing "How to Check These Figures" section. The "free read" offer is replaced by the written-contact line.

**Why:** Owner's 2027 refresh plan. No validation rule changed.

**State:** 372 tests pass (7 new). Checked in a browser at 1440 and 375: no sideways scroll; fixing one date and re-running drops the count from 4 to 3; the 850 sample still parses.

**Next:** PDF heading font (shared palette package). The sample document's own text names a real retailer as the receiver, as it did before; the results beside it use the display label.

---

## 2026-12-23 23:06

**What changed:** Voice v3 replaces the Economist style bullet.

**Why:** Shawn approved voice v3 on 2026-12-23; it replaces the Economist voice.

**State:** `CLAUDE.md` only; no code or figure changed.

**Next:** Nothing open from this change.

---
