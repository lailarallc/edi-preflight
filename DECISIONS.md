# edi-preflight — Decisions Log

Permanent record of choices that should survive session turnover.
If a decision is reversed, strike it through and add the replacement
below — don't delete.

---

## Format

Each entry:
- **Date** — when decided
- **Decision** — one sentence, imperative voice
- **Why** — the reasoning, including what was tried and rejected
- **Scope** — what this applies to (file, chunk, deliverable, or "global")
- **Do not** — explicit anti-instructions, if any

---

## Architecture & Pipeline

### 2026-05-12 — Build a custom X12 parser instead of using pyx12 or bots-edi
- **Why:** Stronger portfolio signal ("we built the parser" vs "we wrapped a library"). No dependency risk from unmaintained libraries. Full control over how retailer quirks are handled — the parser only needs to handle 850 and 856, not all X12 transaction sets. pyx12 is mature but old; bots-edi is more active but small community.
- **Scope:** global — affects all parsing, extraction, and validation code
- **Do not:** Pull in pyx12, bots-edi, or any other EDI parsing library

### 2026-05-12 — Retailer detection uses pattern matching on ISA/GS identifiers
- **Why:** Retailer ISA/GS IDs are trading-partner-specific and not universally published. Exact ID configuration would require each user to know their trading partner's ISA06 value. Pattern matching on name substrings (WALMART, AMAZON, AMZN, WMT, etc.) plus known DUNS IDs covers the common cases for a lead-gen tool. Falls back to "Unknown" with manual retailer selection as escape hatch.
- **Scope:** src/envelope.py — retailer detection logic
- **Do not:** Require users to configure exact retailer IDs before using the tool

### 2026-05-15 — All JavaScript must be in external files, never inline
- **Why:** CSP `script-src 'self'` blocks inline `onclick` attributes and `<script>` blocks. This broke all interactive elements on the production site. External `.js` files served from `/static/` are allowed by `'self'`. Using `addEventListener` with `data-*` attributes instead of inline handlers.
- **Scope:** All templates (base.html, index.html, any future templates)
- **Do not:** Add inline `onclick`, `onsubmit`, or `<script>` blocks to templates. All JS goes in `/static/*.js`.

### 2026-05-15 — Use CSS classes instead of inline style attributes for visibility
- **Why:** CSP `style-src 'self'` (even with `'unsafe-inline'` added later as fallback) can strip inline `style` attributes. Using CSS classes for show/hide is CSP-safe and more maintainable.
- **Scope:** All templates
- **Do not:** Use `style="display: none"` or similar inline styles for layout control. Use CSS classes toggled by JavaScript.

---

### 2026-12-16 — Export endpoints reject input over 2 MB with a 413
- **Why:** /parse and /validate stopped at 2 MB, but the export forms accepted up to the 8 MB parser ceiling and fed it to PDF generation on a 256 MB VM. A plain-text 413 matches the existing plain-text 400s on the same routes.
- **Scope:** `_too_large_response` in `src/main.py`, called first in `_extract_po_or_error` and `_validate_856_or_error`. Measured in UTF-8 bytes, like `_read_edi_content`.
- **Do not:** add an endpoint that accepts EDI text without passing it through `_read_edi_content` or `_too_large_response`. The routes today: /parse, /validate, /export/csv, /export/pdf, /export/validation-pdf.

### 2026-12-16 — Deploy waits for the drift gate and the full test suite
- **Why:** fly-deploy.yml shipped every push to main with no test dependency. Workflows cannot `needs:` each other, so a `gates` job in fly-deploy.yml repeats ci.yml's test command and the drift gate (same pattern as decompose-sales-penetration). client-mode is not a gate: it needs a token, and a token expiry must not block a deploy. setup-flyctl is pinned to the 1.6 release SHA (ed8efb3), which differs from master only in CODEOWNERS/dependabot files.
- **Safe default taken for the owner:** committed on the branch only; merging triggers a production deploy, so the merge is the owner's call.
- **Do not:** change the test command in ci.yml without changing the gates job in fly-deploy.yml to match.

## Data & Schema

[Decisions about data sources, schemas, transformations]

---

## Visualization

[Chart conventions, palette decisions, interactivity choices]

---

## Output Formats

### 2026-05-12 — Use ReportLab for PDF generation
- **Why:** ReportLab is the Python standard for programmatic PDF generation — stronger portfolio signal than lighter alternatives. Considered fpdf2 (simpler API, sufficient for tables) and WeasyPrint (HTML-to-PDF, but requires Cairo/Pango system libraries which complicate Fly.io Docker). ReportLab is pure Python, no system deps, and gives enough layout control for the 856 validation report PDFs later (severity badges, dollar estimates, three-layer reports).
- **Scope:** src/export_pdf.py and any future PDF export modules
- **Do not:** Pull in WeasyPrint or add system-level rendering dependencies

---

## Writing & Voice

### 2026-12-06 — Label per-unit chargeback fees on the results tile as model assumptions
- **Decision:** Each "Est. Chargebacks" tile carries a line "Model assumption: $X per affected <unit>".
- **Why:** The fee is a hard-coded per-unit rate in each `validate_856_<retailer>.py` `_FEES` table, not computed from the user's data. The demo's $1.00 is `invalid_sscc18_format` in `validate_856_walmart.py`. The reader should see that the dollar figure is rate x count, and that the rate is assumed.
- **Scope:** `src/templates/partials/validation_results.html` summary tiles. Values unchanged.
- **Do not:** change a fee value as part of a labeling change.

### 2026-12-06 — Every chargeback fee is an unsourced model assumption; no real retailer name beside one (owner ruling)
- **Decision:** All per-unit fees in every `_FEES` table ($1, $25, $50, $75, $150) are labeled on the results page and in the validation PDF as model assumptions: "Assumed rates, not the retailer's published fee schedule." Wherever those dollars appear, the retailer is shown by display label: National mass retailer (Walmart), Online retailer (Amazon), Distributor A (UNFI), Distributor B (KeHE), Club retailer (Costco).
- **Why:** The fees have no linked source, so they cannot be presented as the retailer's fees, and a real retailer name may not sit beside an assumed dollar amount. The earlier "verified 2026-08" code comment in `validate_856_walmart.py` named no URL and is replaced.
- **Scope:** `validation_results.html` (badge, tile, per-finding fee, Layer 3 heading, chargeback table and notes), `export_validation_pdf.py` (title, verdict line, tables, notes), finding messages in `validate_856_common.py` ("this retailer"), `_RETAILER_DISPLAY_LABELS` in `main.py`. Real names remain in the retailer selector, the sample buttons, file and module names, rule YAML, the results-CTA mailto (no dollar figure), and `client_mode.py`.
- **Extended (owner ruling 2026-12-07):** the 850 parse page and its CSV and PDF exports show PO dollar amounts, so the retailer badge, the CSV "Retailer" column and the PDF title use the same display labels. "Online retailer" stays for Amazon. The sample buttons and the results-CTA email link keep real names. Party names parsed from a user's document are shown as parsed; the repo's own 850 samples carry label names in their N1/N3 segments instead (e.g. "NATIONAL MASS RETAILER RDC 7033"), and ISA/GS IDs keep the real names because retailer detection reads them. The no-real-name tests match case-insensitively over every 850 sample page.
- **Do not:** show a real retailer name in any sentence, heading, table or tile that carries a fee or chargeback dollar; call a fee "verified" or "published" without a source opened that day and cited with its date.

---

## Third-Party Integrations

### 2026-05-16 — Use business identity in all public-facing assets
- **Why:** Personal Gmail and "Shawn P." attribution undercuts professional positioning for prospect-facing tools. Consistent company identity builds credibility.
- **Scope:** All CTAs, footers, README attributions, and contact links across Lailara projects.
- **Do not:** Use personal email addresses in client-facing or prospect-facing tools.

### 2026-05-16 — Remove analytics until properly configured
- **Why:** A placeholder `GA_MEASUREMENT_ID` in page source signals "unfinished" to technical reviewers. No analytics is invisible; broken analytics is visible.
- **Scope:** Any third-party script integration (analytics, chat widgets, etc.)
- **Do not:** Ship script tags with placeholder IDs or "replace this" comments.

### 2026-05-22 — Lead generation handled outside edi-preflight
- **Why:** User decided to handle lead gen differently rather than embedding CTAs in the free tool.
- **Scope:** All edi-preflight UI and content.
- **Do not:** Re-add lead-gen CTAs, gating, or audit-service upsells to the tool without explicit decision to reverse this.

### 2026-07-30 — Neutralize untrusted EDI text before it enters generated artifacts
- **Why:** Pasted/uploaded EDI is untrusted. Raw field values reaching a ReportLab `Paragraph` are parsed as mini-HTML — an angle bracket raises ValueError and 500s the export. Raw values written to CSV are executed as formulas by Excel/Sheets when they start with `=`, `+`, `-`, or `@`. Both were live findings this session.
- **Scope:** Every document/export generator fed by user EDI — ReportLab PDFs (`export_pdf.py`, `export_validation_pdf.py`), CSV (`export_csv.py`), and any future exporter.
- **Do not:** Pass a user-derived string into a ReportLab `Paragraph` without `xml.sax.saxutils.escape`, or write a user-derived CSV cell without the formula-trigger guard. Server-controlled labels (e.g. retailer names) are exempt only when verifiably non-user-derived.

---

## Reversed / Superseded

When a decision is overturned:
1. Strike through the original entry above (don't delete)
2. Add a new entry below with the replacement decision
3. Note the link in both directions

This preserves the history of why something is the way it is.

## 2026-12-23 — The page opens on the broken sample, validated on the server

- **Decision:** `GET /` validates the sample 856 through the same `_run_validation` the `/validate` route uses and renders the findings into the page.
- **Alternatives:** (a) have the browser fetch and submit the sample after load. Rejected: the report would appear late and not at all without scripts. (b) Store the rendered findings. Rejected: a second copy that could drift from the validator.
- **Why:** the headline count comes from the validator on every load, and a test holds the landing page's findings equal to the `/validate` response for the same document.
- **Plain English:** one sentence per rule_id, kept beside the technical message, not in place of it. The person fixing the file needs the segment and element; a reader who does not know X12 needs the sentence.

