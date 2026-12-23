# edi-preflight — Current Work Plan

The current arc of work. Updated when the arc changes, not every
session. For session-by-session state, see HANDOFF.md.

---

## 2027 refresh pass (2026-12-23, branch refresh-2027)

Owner-directed, from the "Lailara 2027 plan, version 3" doc. One pass, one pull request.

- [x] Broken sample on arrival: the page opens on the sample 856 (`samples/walmart/856_bad_dtm.edi`), already validated on the server, with the outbound tab first. If the sample cannot be read, the page opens on the empty forms
- [x] Errors in plain English: one sentence per rule in `src/plain_english.py`, shown under each finding; a test fails if a rule has no sentence
- [x] 2027 colors (logo green buttons and tab line, deep navy headings, berry in place of orange, dark forest footer); red stays on blocking errors; Source Serif 4 headings; Playfair web fonts removed; shared tab icon
- [x] Header with the Lailara LLC wordmark and the tool name; three-lane footer
- [x] "Counted" headline, first-person line, invented-company sentence; closing "How to Check These Figures" section
- [x] The "free read" and "No call" offers and the /services link are replaced by "Describe it in writing. I reply within one business day."; the mailto summary is removed
- [x] Validation PDF: berry in place of orange and amber
- [ ] PDF headings still use Playfair Display (`src/brand_fonts/` is vendored from the shared palette package; fix there, then re-vendor)
- [ ] New screenshot, video and share image: redone once and last (website repo)

---

## Goal

Harden, complete the product layer, and improve code quality so
edi-preflight can go live as a working lead-gen asset. Derived from the
full project audit (2026-05-15, see AUDIT.md).

## Why this arc, why now

The engineering is done (23/23 MVP tasks, 254 tests). But the tool
can't answer its business question — "does this generate leads?" —
because it has no lead-gen mechanism, isn't deployed, and lacks
production hardening. The landscape scan confirmed the position is
unique (no competitor combines free + retailer-specific + chargeback
dollars), so the gap is product completion, not more features.

## Business question this arc answers

Same as the MVP arc: Can a free two-mode EDI tool generate qualified
leads for a $15K–$25K EDI Health Audit engagement from specialty food
brands doing EDI manually?

This arc adds the mechanisms needed to actually measure the answer.

---

## Decomposition: Production + Product + Quality

### Milestone 7: Pre-deploy hardening

Low-effort, high-importance fixes that must ship before `flyctl deploy`.
All items are independent and parallelizable.

- [x] 7.1: Add input size limit
    - Depends on: none
    - Done when: Uploaded files and pasted text capped at 2MB.
      Oversized input returns a clear error message with the limit
      stated. Test covers the rejection path.

- [x] 7.2: Self-host HTMX
    - Depends on: none
    - Done when: `htmx.min.js` served from `/static/`, CDN script tag
      removed from `base.html`. No external JS dependencies.

- [x] 7.3: Add security headers middleware
    - Depends on: none
    - Done when: All responses include Content-Security-Policy,
      X-Content-Type-Options (nosniff), X-Frame-Options (DENY), and
      Referrer-Policy. CSP allows `'self'` only for scripts (after 7.2
      removes the CDN).

- [x] 7.4: Fix async endpoint blocking
    - Depends on: none
    - Done when: POST endpoints (`/parse`, `/validate`, `/export/*`)
      are sync `def` (not `async def`), so FastAPI runs them in the
      thread pool automatically. Existing tests still pass.

- [x] 7.5: Production-harden FastAPI and Docker
    - Depends on: none
    - Done when: OpenAPI docs disabled (`docs_url=None`,
      `openapi_url=None`). Dockerfile adds a non-root `appuser` and
      runs as that user. Export filenames sanitized (strip
      non-alphanumeric chars from PO number / shipment ID). Generic
      exception catch blocks return a fixed message, not `str(e)`.

### Milestone 8: Product completion

The moves that connect the working tool to the business purpose.
Without these, the tool works but generates zero leads.

- [x] 8.1: Add lead-gen CTA
    - Depends on: none
    - Done when: Results pages (both 850 and 856) show a non-intrusive
      CTA section below the output. Copy references the EDI Health
      Audit and links to a contact/booking page. Not a modal, not a
      gate — a clear next step for users who found value. Footer also
      includes a brief "Built by [company]" with link.

- [x] 8.2: Add "Try a sample" buttons
    - Depends on: none
    - Done when: Both mode panels show a "Try a sample" link that
      loads a representative EDI document into the textarea and
      auto-submits. Inbound mode loads a Walmart 850 with allowances.
      Outbound mode loads a Walmart 856 with errors (so the user sees
      findings). Samples served from a new endpoint or embedded in the
      template.

- [x] 8.3: Add SEO meta tags and favicon
    - Depends on: none
    - Done when: `base.html` includes meta description, Open Graph
      tags (title, description, type, url), and a favicon. Description
      targets the search query "free EDI validation tool" and
      references specialty food brands.

- [x] 8.4: Add responsive CSS breakpoints
    - Depends on: none
    - Done when: Data tables scroll horizontally on narrow screens.
      Form layout stacks vertically on mobile. Address grid stacks.
      Tested at 375px (phone) and 768px (tablet) widths. No horizontal
      overflow on any page state.

- [x] 8.5: Add analytics
    - Depends on: none
    - Done when: Privacy-respecting analytics (Plausible, Fathom, or
      similar — no cookies, no PII) tracks page views and custom
      events for parse submissions, validate submissions, and export
      downloads. Script tag added to `base.html`. Event firing added
      to relevant endpoints or HTMX attributes.

### Milestone 9: Code quality

Improves maintainability and test confidence. Items are independent
unless noted.

- [x] 9.1: Add endpoint tests for main.py
    - Depends on: 7.1, 7.4, 7.5 (tests should cover hardened behavior)
    - Done when: TestClient tests cover all 7 routes: GET `/`,
      POST `/parse` (valid + invalid + file upload), POST `/validate`
      (valid + invalid + retailer override + wrong transaction type),
      POST `/export/csv`, `/export/pdf`, `/export/validation-pdf`
      (valid + error cases). Content-Disposition headers verified.
      Error responses verified.

- [x] 9.2: Migrate Walmart validator to RetailerConfig
    - Depends on: none
    - Done when: `validate_856_walmart.py` is a thin wrapper (~30–40
      lines) using `RetailerConfig` + `run_retailer_checks()` from
      `validate_856_common.py`, matching the pattern of the other four
      retailers. All existing Walmart validation tests pass unchanged.
      `_validate_sscc18` removed from Walmart module (common version
      used). Net line reduction of ~200+.

- [x] 9.3: Add tests for untested validation rules
    - Depends on: none
    - Done when: Dedicated tests exercise all 9 previously untested
      rule paths in `validate_856.py`: GS/GE mismatch, SE count
      mismatch, wrong GS functional ID, no shipment HL, no transaction
      set, invalid BSN time, missing BSN shipment ID, invalid transport
      method, missing SN1 UOM. Each test provides a crafted input that
      triggers the specific rule and asserts the correct finding.

- [x] 9.4: Add tests for validate_856_common.py
    - Depends on: none
    - Done when: New `tests/test_validate_856_common.py` covers:
      unknown HL level, pack level with children, early returns for
      `require_prf=False`, `require_sscc18=False`,
      `check_catch_weight=False`. At least 5 new tests.

- [x] 9.5: Resolve YAML rule files
    - Depends on: none (decision task)
    - Done when: Either (A) YAML files deleted and `rules/README.md`
      updated to note that retailer specs are defined in Python
      modules, or (B) YAML files loaded at runtime via PyYAML and
      `RetailerConfig` generated from them. Current state (exists but
      unused) resolved either way.

- [x] 9.6: Extract shared formatting utilities
    - Depends on: none
    - Done when: `_format_date`, `_format_currency`, `_format_quantity`
      live in one place (e.g., `src/formatting.py`) and are imported by
      `main.py`, `export_pdf.py`, and `export_validation_pdf.py`.
      Duplicates removed. Existing tests pass.

- [x] 9.7: Factor out validation pipeline helper
    - Depends on: none
    - Done when: The tokenize→parse→validate→retailer chain in
      `/validate` and `/export/validation-pdf` is extracted into a
      `_validate_or_error` helper (matching the existing
      `_extract_po_or_error` pattern). Both endpoints use the helper.

- [x] 9.8: Add CI pipeline
    - Depends on: none
    - Done when: `.github/workflows/ci.yml` runs `pytest` on push and
      PR to main. Python version matches `requires-python` in
      `pyproject.toml` (3.11+). Badge in README.

- [x] 9.9: Fix minor test issues
    - Depends on: none
    - Done when: Amazon retailer name test assertion fixed (remove
      vacuous `or` disjunct). `_validate_sscc18` import in Walmart
      tests updated to use the public common version (or test through
      the public `validate_856_walmart()` interface). Unused
      `EnvelopeError` imports removed from `extract_850.py` and
      `validate_856.py`. `_collect_all_nodes` renamed to drop
      underscore prefix.

---

## Improvement arc: 2026-12-16 (/improve batch)

**Goal:** Improvement pass: close the open items from the 2026-09-23 audit and the 2026-12-07 handoff that can be finished and verified without Docker, production or owner rulings.

**Why this arc, why now:** Batch /improve run on 2026-12-16 (no owner interview; HANDOFF open items and the 2026-09-23 audit count as owner concerns). The audit found the deploy ungated by tests, the export endpoints skipping the 2 MB limit, and stale docs and CI labels.

**Tasks:**
- [x] Export endpoints enforce the 2 MB input limit (413), with tests at the limit, over it, and for multibyte text
- [x] Fly deploy needs a gates job (drift gate + `python -m pytest tests/ -q`); setup-flyctl pinned to the 1.6 SHA
- [x] client-mode.yml: version labels match v0.2.2; missing-token error points to the org secret; lib URL names lailarallc
- [x] README CI badge points at lailarallc; README states chargeback dollars rest on assumed fees
- [x] CLAUDE.md stack section matches pyproject.toml and the five retailers
- [x] Costco module docstring loses the unsourced "highest chargebacks" claim
- [x] ce-code-review run; boundary/multibyte test gap fixed

**Out of scope (deferred, with reason):**
- Multi-ST interchanges: the whole 856 validator (all three layers, not only ST/SE checks) reads `envelope.transactions[0]`. A fix is a design change, not a patch. Stays in Backlog.
- Dockerfile `pip install .` / dependency upper bounds: Docker is broken on this machine, so an image change cannot be verified here.
- `permissions: contents: read` on workflows and `timeout-minutes` on the gates job (P3 review findings, below the confidence gate).
- README's "hundreds of dollars per shipment" line: an unsourced dollar claim; owner-class, logged under Needs you in HANDOFF.
- `client_mode.py` real retailer name: owner ruling 2026-12-06 keeps real names there.

**Definition of done:**
- `python -m pytest tests/ -q` passes with the new export tests (374 passed)
- `python scripts/check_canonical_drift.py` clean
- fly-deploy.yml `deploy` job has `needs: gates`; no `uses:` line in fly-deploy.yml ends in `@master`
- No "v0.2.1" or "MsShawnP" in client-mode.yml; no "MsShawnP" in README.md

---

## Backlog

- 856 structural checks (`st_se_mismatch`, `se_count_mismatch`, `se_count_nonnumeric`) read only the first ST/SE pair in a file; later transaction sets in a multi-ST interchange go unchecked. (2026-12-11, from #9)

---

## Out of scope for this arc

- Cinderhaven 90-day case study and synthetic dataset
- EDI transmission (AS2/SFTP/VAN integration)
- Auto-repair / auto-fix of outbound documents
- Real-time monitoring or alerting
- Document types beyond 850 and 856
- Direct ERP/order-system integration
- Custom domain setup
- Client-specific local deliverable tooling
- Rate limiting (evaluate after deploy based on actual traffic)

## Definition of done for this arc

- [x] All Milestone 7 items complete — tool is safe to deploy
- [x] All Milestone 8 items complete — tool can generate and measure
      leads
- [x] All Milestone 9 items complete — code is clean and well-tested
- [x] Deployed and accessible at edi.lailarallc.com
- [x] 297 tests passing (up from 254)

---

## Arc history

### 2026-05-14 — Ship MVP: two-mode EDI tool for five retailers
- Outcome: All 23 tasks complete. Inbound 850 parser + outbound 856
  validator covering Walmart, Amazon, UNFI, KeHE, Costco. CSV/PDF
  export. 254 tests passing. Deploy config shipped but `flyctl deploy`
  not run.
- Tag: none (no deploy yet)

---

## Improvement History

### 2026-09-23 — Audit (health check only)
- **Findings:** 0 critical, 5 important, 3 nice-to-have
- **Top concerns:** The Fly deploy workflow runs on every push to main with no dependency on the CI test job, so a failing commit still ships to edi.lailarallc.com (flyctl action is also pinned to @master). The three /export/* endpoints skip the 2 MB input check that /parse and /validate enforce, accepting up to the 8 MB parser ceiling into PDF generation on a 256 MB VM. HANDOFF.md stops at 2026-07-30 despite ~17 later commits (client mode, drift gate, fonts, OG), and CLAUDE.md's stack section still lists pyx12/bots-edi, pandas and weasyprint. Also: dependencies are floor-only (>=) and hand-duplicated in the Dockerfile; client-mode.yml labels say v0.2.1 while installing v0.2.2 and its error text points to per-repo secrets; README badge still points at MsShawnP; static assets have no cache-busting. 336 tests pass; canonical drift gate clean. Manual security/code-quality/data pass replaced the automated reviews.
- **Action taken:** Audit only — no fixes this session
- **Next review:** 2026-12-22

### 2026-12-16 — Improvement pass
- **Trigger:** scheduled review (/improve batch 2026-12-16)
- **What was reviewed:** code (main.py, validators, fee math), tests, workflows, dependencies, README/CLAUDE.md, git history (gitleaks: no leaks), ce-code-review (7 reviewers)
- **What was fixed:** 2 MB limit on the three export endpoints (+3 test functions, 9 cases); deploy gated on drift gate + tests, flyctl pinned; client-mode.yml labels/secret guidance/URL; README badge and assumed-fee wording; CLAUDE.md stack; Costco docstring claim
- **Deferred:** multi-ST validation (design change); Dockerfile/dependency pinning (no Docker); workflow permissions/timeouts (P3); README unsourced dollar line (owner)
- **Next review:** 2027-01-13
