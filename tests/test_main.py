"""Endpoint tests for the FastAPI application."""

import csv
import io
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

SAMPLES = Path(__file__).parent.parent / "samples"


def _read_sample(retailer: str, filename: str) -> str:
    return (SAMPLES / retailer / filename).read_text()


class TestIndex:
    def test_returns_html(self):
        r = client.get("/")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]

    def test_contains_mode_tabs(self):
        r = client.get("/")
        assert "Inbound 850 Parser" in r.text
        assert "Outbound 856 Validator" in r.text


class TestStylesheetVersion:
    def test_link_carries_content_hash(self):
        import hashlib

        css = Path(__file__).parent.parent / "src" / "static" / "style.css"
        digest = hashlib.sha256(css.read_bytes()).hexdigest()[:12]
        r = client.get("/")
        assert f'href="/static/style.css?v={digest}"' in r.text


class TestSecurityHeaders:
    def test_csp_header_present(self):
        r = client.get("/")
        assert "Content-Security-Policy" in r.headers
        assert "default-src 'self'" in r.headers["Content-Security-Policy"]

    def test_nosniff_header(self):
        r = client.get("/")
        assert r.headers["X-Content-Type-Options"] == "nosniff"

    def test_frame_deny(self):
        r = client.get("/")
        assert r.headers["X-Frame-Options"] == "DENY"


class TestSampleEndpoint:
    def test_returns_850_sample(self):
        r = client.get("/sample/850")
        assert r.status_code == 200
        assert "ISA*" in r.text

    def test_returns_856_sample(self):
        r = client.get("/sample/856")
        assert r.status_code == 200
        assert "ISA*" in r.text

    def test_unknown_type_returns_404(self):
        r = client.get("/sample/999")
        assert r.status_code == 404


class TestParse850:
    def test_parse_valid_850(self):
        edi = _read_sample("walmart", "850_basic.edi")
        r = client.post("/parse", data={"edi_text": edi})
        assert r.status_code == 200
        assert "4500012345" in r.text

    def test_parse_empty_input(self):
        r = client.post("/parse", data={"edi_text": ""})
        assert r.status_code == 200
        assert "No input provided" in r.text

    def test_parse_invalid_edi(self):
        r = client.post("/parse", data={"edi_text": "not valid EDI"})
        assert r.status_code == 200
        assert "error" in r.text.lower()


class TestValidate856:
    def test_validate_clean_856(self):
        edi = _read_sample("walmart", "856_clean.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "auto"})
        assert r.status_code == 200

    def test_validate_856_with_issues(self):
        edi = _read_sample("walmart", "856_wrong_hl_order.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "walmart"})
        assert r.status_code == 200
        assert "finding" in r.text.lower() or "Finding" in r.text

    def test_chargeback_tile_labels_the_per_case_fee_as_a_model_assumption(self):
        edi = _read_sample("walmart", "856_bad_dtm.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "walmart"})
        assert r.status_code == 200
        assert "Model assumption: $1.00 per affected case" in r.text

    def test_chargeback_tile_says_rates_are_not_the_published_schedule(self):
        edi = _read_sample("walmart", "856_bad_dtm.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "walmart"})
        assert "Assumed rates, not the retailer&rsquo;s published fee schedule." in r.text

    def test_chargeback_tile_label_has_no_long_dash(self):
        edi = _read_sample("walmart", "856_bad_dtm.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "walmart"})
        assert "Est. Chargebacks: 1 &times; per case" in r.text
        assert "Est. Chargebacks —" not in r.text


# Every sample that produces an assumed chargeback dollar, per retailer, with the
# display label that must replace the real name on the results page.
# KeHE has no fee-bearing sample, so its row runs the Walmart bad-DTM file
# (an SSCC-18 defect) under the KeHE ruleset.
_FEE_SAMPLES = [
    ("walmart", "walmart", "856_bad_dtm.edi", "National mass retailer"),
    ("amazon", "amazon", "856_missing_sscc18.edi", "Online retailer"),
    ("unfi", "unfi", "856_missing_catch_weight.edi", "Distributor A"),
    ("kehe", "walmart", "856_bad_dtm.edi", "Distributor B"),
    ("costco", "costco", "856_missing_segments.edi", "Club retailer"),
]
_REAL_NAMES = ["Walmart", "Amazon", "UNFI", "KeHE", "Costco"]
_REAL_NAME_PATTERN = re.compile("|".join(_REAL_NAMES), re.IGNORECASE)
_SAMPLE_850S = sorted(SAMPLES.glob("*/850_*.edi"))


def _real_names_in(text: str) -> list[str]:
    """Real retailer names in any letter case (sample N1 names are capitals)."""
    return sorted(set(m.group(0) for m in _REAL_NAME_PATTERN.finditer(text)))


def _visible_results_text(html: str) -> str:
    """Results HTML minus attribute values (mailto href, hidden inputs), which
    are not displayed beside the dollar figures."""
    return re.sub(r'="[^"]*"', '=""', html)


class TestNoRealRetailerNameBesideAssumedDollars:
    @pytest.mark.parametrize("retailer,sample_dir,filename,label", _FEE_SAMPLES)
    def test_results_page_shows_label_not_real_name(self, retailer, sample_dir, filename, label):
        edi = _read_sample(sample_dir, filename)
        r = client.post("/validate", data={"edi_text": edi, "retailer": retailer})
        assert r.status_code == 200
        assert "Model assumption:" in r.text, f"{retailer}: expected an assumed fee"
        visible = _visible_results_text(r.text)
        assert label in visible
        assert _real_names_in(visible) == [], f"{retailer}: real name on the results page"

    def test_850_results_page_shows_label_not_real_name(self):
        edi = _read_sample("walmart", "850_with_allowances.edi")
        r = client.post("/parse", data={"edi_text": edi})
        assert r.status_code == 200
        visible = _visible_results_text(r.text)
        assert ">National mass retailer<" in visible
        assert _real_names_in(visible) == []

    @pytest.mark.parametrize("path", _SAMPLE_850S, ids=lambda p: f"{p.parent.name}/{p.name}")
    def test_every_850_sample_page_has_no_real_name_in_any_case(self, path):
        r = client.post("/parse", data={"edi_text": path.read_text()})
        assert r.status_code == 200
        assert _real_names_in(_visible_results_text(r.text)) == []

    def test_850_csv_export_uses_the_display_label(self):
        edi = _read_sample("walmart", "850_with_allowances.edi")
        r = client.post("/export/csv", data={"edi_text": edi})
        assert r.status_code == 200
        rows = list(csv.reader(io.StringIO(r.text)))
        assert rows[0][1] == "Retailer"
        assert rows[1:] and all(row[1] == "National mass retailer" for row in rows[1:])

    def test_850_pdf_export_receives_the_display_label(self, monkeypatch):
        # PDF text is font-subset encoded; capture the label handed to the exporter.
        seen = {}

        def _capture(po, retailer_label):
            seen["label"] = retailer_label
            return b"%PDF-"

        monkeypatch.setattr("src.main.export_850_pdf", _capture)
        edi = _read_sample("walmart", "850_with_allowances.edi")
        client.post("/export/pdf", data={"edi_text": edi})
        assert seen["label"] == "National mass retailer"

    def test_validation_pdf_receives_the_display_label(self, monkeypatch):
        # The PDF's text is font-subset encoded, so capture the label the
        # endpoint hands the exporter instead of parsing the PDF bytes.
        seen = {}

        def _capture(result, retailer_label):
            seen["label"] = retailer_label
            return b"%PDF-"

        monkeypatch.setattr("src.main.export_validation_pdf", _capture)
        edi = _read_sample("walmart", "856_bad_dtm.edi")
        client.post("/export/validation-pdf", data={"edi_text": edi, "retailer": "walmart"})
        assert seen["label"] == "National mass retailer"

    def test_validate_empty_input(self):
        r = client.post("/validate", data={"edi_text": "", "retailer": "auto"})
        assert r.status_code == 200
        assert "No input provided" in r.text

    def test_validate_invalid_edi(self):
        r = client.post("/validate", data={"edi_text": "garbage", "retailer": "auto"})
        assert r.status_code == 200
        assert "error" in r.text.lower()

    def test_validate_850_as_856_shows_warning(self):
        edi = _read_sample("walmart", "850_basic.edi")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "auto"})
        assert r.status_code == 200
        assert "not an 856" in r.text


class TestExportCSV:
    def test_export_csv_returns_csv(self):
        edi = _read_sample("walmart", "850_basic.edi")
        r = client.post("/export/csv", data={"edi_text": edi})
        assert r.status_code == 200
        assert r.headers["content-type"] == "text/csv; charset=utf-8"
        assert "Content-Disposition" in r.headers

    def test_export_csv_invalid_input(self):
        r = client.post("/export/csv", data={"edi_text": "bad"})
        assert r.status_code == 400


class TestExportPDF:
    def test_export_pdf_returns_pdf(self):
        edi = _read_sample("walmart", "850_basic.edi")
        r = client.post("/export/pdf", data={"edi_text": edi})
        assert r.status_code == 200
        assert r.headers["content-type"] == "application/pdf"

    def test_export_pdf_invalid_input(self):
        r = client.post("/export/pdf", data={"edi_text": "bad"})
        assert r.status_code == 400


class TestExportValidationPDF:
    def test_export_validation_pdf_returns_pdf(self):
        edi = _read_sample("walmart", "856_clean.edi")
        r = client.post("/export/validation-pdf", data={"edi_text": edi, "retailer": "walmart"})
        assert r.status_code == 200
        assert r.headers["content-type"] == "application/pdf"

    def test_export_validation_pdf_invalid_input(self):
        r = client.post("/export/validation-pdf", data={"edi_text": "bad", "retailer": "auto"})
        assert r.status_code == 400


class TestMalformedButTokenizableInput:
    """Input that tokenizes and parses but trips the validators must return a
    friendly error/finding, never a 500."""

    def test_validate_non_numeric_se_count_does_not_500(self):
        edi = _read_sample("walmart", "856_clean.edi").replace("SE*35*", "SE*ABC*")
        r = client.post("/validate", data={"edi_text": edi, "retailer": "walmart"})
        assert r.status_code == 200
        # Surfaced as a finding, not a crash and not a generic error page.
        assert "not a number" in r.text

    def test_export_validation_pdf_non_numeric_se_count_does_not_500(self):
        edi = _read_sample("walmart", "856_clean.edi").replace("SE*35*", "SE*ABC*")
        r = client.post(
            "/export/validation-pdf", data={"edi_text": edi, "retailer": "walmart"}
        )
        # Either a valid PDF or a friendly 400 — never a 500.
        assert r.status_code in (200, 400)


class TestInputSizeLimit:
    def test_oversized_paste_rejected(self):
        huge = "ISA*" + "X" * (3 * 1024 * 1024)
        r = client.post("/parse", data={"edi_text": huge})
        assert r.status_code == 200
        assert "2 MB" in r.text

    @pytest.mark.parametrize(
        "path", ["/export/csv", "/export/pdf", "/export/validation-pdf"]
    )
    def test_oversized_export_rejected_before_processing(self, path):
        huge = "ISA*" + "X" * (3 * 1024 * 1024)
        r = client.post(path, data={"edi_text": huge})
        assert r.status_code == 413
        assert "2 MB" in r.text

    @pytest.mark.parametrize(
        "path", ["/export/csv", "/export/pdf", "/export/validation-pdf"]
    )
    def test_export_at_exactly_the_limit_is_not_rejected_for_size(self, path):
        at_limit = "ISA*" + "X" * (2 * 1024 * 1024 - 4)
        r = client.post(path, data={"edi_text": at_limit})
        assert r.status_code != 413

    @pytest.mark.parametrize(
        "path", ["/export/csv", "/export/pdf", "/export/validation-pdf"]
    )
    def test_export_limit_counts_utf8_bytes_not_characters(self, path):
        # 1.1M characters, 2.2 MB once encoded: over the limit in bytes only.
        multibyte = "ISA*" + "\u00e9" * (1_100_000)
        r = client.post(path, data={"edi_text": multibyte})
        assert r.status_code == 413


class TestSampleOnArrival:
    """The landing page opens on the broken sample 856, already validated."""

    def test_page_opens_on_the_sample_findings(self):
        r = client.get("/")
        assert r.status_code == 200
        assert "The validator found 4 errors in this sample ship notice." in r.text
        assert "856 ASN Validation" in r.text

    def test_sample_copy_matches_what_the_sample_actually_breaks(self):
        # The intro says: three dates in the wrong format and a label number
        # two digits too long. If the sample changes, that sentence must too.
        from src.envelope import parse_envelope
        from src.main import _SAMPLE_FILES, _run_validation
        from src.x12_tokenizer import tokenize

        content = _SAMPLE_FILES["856"].read_text()
        result = _run_validation(parse_envelope(tokenize(content)), content)["result"]
        assert sorted(f.rule_id for f in result.findings) == [
            "invalid_bsn_date", "invalid_dtm_date", "invalid_dtm_date", "invalid_sscc18_format",
        ]
        sscc = next(f for f in result.findings if f.rule_id == "invalid_sscc18_format")
        assert "is 20 digits" in sscc.message

    def test_landing_page_and_validate_route_render_the_same_findings(self):
        sample = client.get("/sample/856").text
        posted = client.post("/validate", data={"edi_text": sample, "retailer": "auto"})
        assert posted.text.strip() in client.get("/").text

    def test_page_falls_back_to_the_empty_forms_when_the_sample_is_missing(self, monkeypatch, tmp_path):
        import src.main as main
        monkeypatch.setitem(main._SAMPLE_FILES, "856", tmp_path / "missing.edi")
        r = client.get("/")
        assert r.status_code == 200
        assert "Check a Ship Notice Before You Send It" in r.text
        assert "856 ASN Validation" not in r.text

    def test_landing_page_shows_no_real_retailer_name_beside_the_assumed_fee(self):
        r = client.get("/")
        results = r.text.split('id="results"', 1)[1].split('class="check"', 1)[0]
        assert _real_names_in(_visible_results_text(results)) == []


class TestPlainEnglish:
    def test_every_rule_the_validator_can_raise_has_a_plain_sentence(self):
        import re as _re
        from pathlib import Path
        from src.plain_english import PLAIN_ENGLISH

        src_dir = Path(__file__).resolve().parent.parent / "src"
        raised = set()
        for path in src_dir.glob("validate_856*.py"):
            raised |= set(_re.findall(r'rule_id="([a-z0-9_]+)"', path.read_text()))
        assert raised, "no rule ids found"
        assert raised - set(PLAIN_ENGLISH) == set()

    def test_findings_carry_the_plain_sentence(self):
        r = client.get("/")
        assert "In plain English:" in r.text
        assert "An SSCC is exactly 18 digits." in r.text
