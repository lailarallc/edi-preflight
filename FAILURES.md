# edi-preflight — Failure Log

What was attempted that didn't work, why it didn't work, and what was
tried next.

Lower bar than DECISIONS.md — capture failures even when they didn't
produce a durable rule. The whole point: future-you (or future-Claude)
shouldn't re-attempt dead ends because the lesson got lost.

---

## Format

### YYYY-MM-DD — [One-line failure description]

**Attempted:** [What was tried]

**Why it didn't work:** [Concrete reason, not "it broke." If the
failure mode was technical, name the specific issue. If the failure
mode was scope or approach, name that.]

**What we tried instead:** [The next attempt, which may also have
failed and may have its own entry below]

**Status:** Resolved / open / abandoned

**Tags:** [keywords for future text-search — e.g., "rendering, pandoc,
quarto" or "scope, scrollytelling, decoration"]

---

## Entries

### 2026-05-12 — Hand-written .edi samples had ISA padding off by one

**Attempted:** Wrote synthetic Walmart 850 samples with "CINDERHAVEN" (11 chars) as receiver ID, padded to 15 chars for ISA08.

**Why it didn't work:** Added 5 trailing spaces instead of 4, making ISA08 = 16 chars. ISA is fixed-length (106 chars total). Off-by-one padding shifted all downstream delimiter positions — sub-element separator and segment terminator were read from wrong byte offsets, triggering a "delimiter conflict" error.

**What we tried instead:** Corrected to 4 trailing spaces (11 + 4 = 15). All three sample files had the same issue and were fixed together.

**Status:** Resolved

**Tags:** edi, isa, padding, delimiter, sample-data

### 2026-05-12 — SAC segment samples had element values at wrong positions

**Attempted:** Wrote SAC (allowance/charge) segments in synthetic 850 samples. Placed amount and percent values immediately after the code field.

**Why it didn't work:** EDI's positional format requires every empty field to be represented as an empty element (consecutive delimiters). SAC04 (agency service code) was omitted, shifting SAC05 (amount), SAC06 (percent qualifier), SAC07 (percent), and SAC12 (handling code) all off by one. Parser read correct positions but got wrong values.

**What we tried instead:** Added explicit empty fields at SAC04 and between SAC07–SAC12. Verified by counting elements: SAC has 15 defined positions and every gap must be delimited.

**Status:** Resolved

**Tags:** edi, sac, allowance, positional-format, sample-data

### 2026-05-12 — Starlette TemplateResponse API changed in v1.0

**Attempted:** Used old-style `templates.TemplateResponse("index.html", {"request": request})` — the signature documented in most FastAPI tutorials.

**Why it didn't work:** Starlette 1.0 (ships with FastAPI 0.136+) changed the signature to `TemplateResponse(request, name, context)`. The old form passes the context dict as the `name` parameter. Jinja2 then tries to use the dict as a cache key, raising `TypeError: unhashable type: 'dict'`. The error is confusing because it surfaces deep in Jinja2 internals, not at the call site.

**What we tried instead:** Changed all calls to `templates.TemplateResponse(request, "index.html", {context})`. TestClient confirmed the fix immediately.

**Status:** Resolved

**Tags:** fastapi, starlette, jinja2, templates, api-change

### 2026-05-12 — ISA padding fix from previous session was incomplete

**Attempted:** Previous session identified and fixed the ISA08 padding bug (16 chars instead of 15). Fix was committed and logged.

**Why it didn't work:** Only the allowances sample (850_with_allowances.edi) was corrected. The basic and catch_weight samples still had "CINDERHAVEN" padded to 16 chars. The 23 extraction tests that load from these two files all failed with the same delimiter-conflict error. Likely cause: the fix was applied to one file and the other two were missed before committing.

**What we tried instead:** Grep-fixed both remaining files. Verified all 80 tests pass.

**Status:** Resolved

**Tags:** edi, isa, padding, sample-data, incomplete-fix

### 2026-05-15 — CSP blocked all inline JavaScript on production

**Attempted:** Deployed with `Content-Security-Policy: script-src 'self'` while index.html still had inline `onclick` handlers and an inline `<script>` block containing `switchMode` and `loadSample` functions.

**Why it didn't work:** `script-src 'self'` blocks ALL inline JavaScript — both `onclick="..."` attributes and `<script>` blocks without a nonce/hash. Every interactive element on the page was dead on arrival in production. The dev server didn't surface this because CSP violations are silent (no JS errors, just ignored handlers).

**What we tried instead:** Externalized all JS to `/static/app.js` and `/static/ga.js`. Replaced `onclick` attributes with `data-*` attributes + `addEventListener` bindings. Moved `app.js` to end of `<body>` (no `defer`) so DOM is guaranteed parsed when bindings run.

**Status:** Resolved

**Tags:** csp, security-headers, inline-js, production-bug

### 2026-05-15 — CSP style-src 'self' stripped inline style attributes

**Attempted:** Outbound panel used `style="display: none;"` to hide it on page load. CSP had `style-src 'self'` without `'unsafe-inline'`.

**Why it didn't work:** `style-src 'self'` blocks inline `style` attributes in HTML. The browser silently stripped `display: none`, making both panels visible simultaneously. The page appeared broken even after the inline JS fix because the layout was wrong.

**What we tried instead:** Replaced `style="display: none;"` with a CSS class `.mode-panel-hidden { display: none; }`. Updated `switchMode()` to toggle the class instead of setting `element.style.display`. Added `'unsafe-inline'` to `style-src` as belt-and-suspenders.

**Status:** Resolved

**Tags:** csp, style-src, inline-styles, production-bug

### 2026-07-30 — Preview browser served stale CSS/JS during UI verification

**Attempted:** Verified design-system CSS and app.js changes by reading computed styles and ARIA state in the preview browser right after editing and reloading the page.

**Why it didn't work:** The browser had cached style.css and app.js. The freshly-served HTML (Cache-Control: no-cache) showed the new ARIA markup, but computed styles and JS behavior read STALE — container still 900px, severity badges still identical, aria-selected not syncing — even though the files on disk were already correct. Nearly misdiagnosed as a failed edit.

**What we tried instead:** Fetched the assets with `cache: 'no-store'` plus a cache-busting query to confirm the SERVER was serving the new files (it was), then force-replaced the stylesheet link to re-apply. Confirmed 1200px + differentiated badges rendered.

**Status:** Resolved (process learning). Also surfaced a real gap: static assets have no cache-busting/versioning, so returning users get stale CSS/JS after a deploy — tracked in HANDOFF Next.

**Tags:** verification, browser-cache, static-assets, preview, false-negative

### 2026-12-07 — No-real-names test missed uppercase retailer names

**Attempted:** Assert that no real retailer name appears in the results page text.

**Why it didn't work:** The check matched mixed case only, so N1 names read from samples ("WALMART RDC 7033") passed beside PO dollar amounts.

**What we tried instead:** Made the check case-insensitive and ran it on all 11 sample 850 pages; renamed 18 sample names to display labels.

**Status:** Resolved

**Tags:** retailer names, labels, test, case-insensitive, samples, 850

### 2026-12-16 — Rewriting a CRLF test file through Python's text mode turned a 9-line change into 587

**Attempted:** Appended tests to `tests/test_main.py` by reading and writing it in Python text mode.

**Why it didn't work:** The file is stored with CRLF in the index (`git ls-files --eol`: i/crlf) while most of `src/` is LF. Universal-newline reading dropped the CRs, so every line showed as changed.

**What we tried instead:** Re-wrote the file with CRLF before committing; the diff dropped to the added lines. Check `git ls-files --eol <file>` before scripted edits.

**Status:** Resolved (process learning)

**Tags:** line endings, crlf, gitattributes, scripted edits
