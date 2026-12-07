"""Tests for 856 validation report PDF export."""

from pathlib import Path

from src.envelope import parse_envelope
from src.export_validation_pdf import export_validation_pdf
from src.validate_856 import (
    Finding,
    Severity,
    ValidationResult,
    validate_856,
)
from src.validate_856_walmart import validate_856_walmart
from src.x12_tokenizer import tokenize

SAMPLES = Path(__file__).parent.parent / "samples" / "walmart"


def _load_validate_export(filename: str, retailer_label: str = "Walmart"):
    raw = (SAMPLES / filename).read_text()
    tokens = tokenize(raw)
    envelope = parse_envelope(tokens)
    result = validate_856(envelope)
    result = validate_856_walmart(result)
    return export_validation_pdf(result, retailer_label)


class TestValidationPdfEscapesHostileText:
    """Finding messages echo raw EDI field values (dates, IDs, descriptions).
    Angle brackets in those reach ReportLab's Paragraph parser and must be
    escaped, not crash the export."""

    def test_angle_brackets_in_finding_message_do_not_crash(self):
        result = ValidationResult(findings=[
            Finding(
                rule_id="test",
                severity=Severity.WILL_CAUSE_CHARGEBACK,
                layer="field",
                message="BSN03 date '<b>05-10' is not in CCYYMMDD format.",
                segment_id="BSN",
                element_id="BSN03",
            ),
        ])
        pdf = export_validation_pdf(result, "Walmart")  # would raise before escaping
        assert pdf[:5] == b"%PDF-"


class TestValidationPdfClean:
    def setup_method(self):
        self.pdf = _load_validate_export("856_clean.edi")

    def test_returns_bytes(self):
        assert isinstance(self.pdf, bytes)

    def test_starts_with_pdf_header(self):
        assert self.pdf[:5] == b"%PDF-"

    def test_non_empty(self):
        assert len(self.pdf) > 1000

    def test_contains_shipment_id(self):
        # ReportLab embeds the title in PDF metadata
        assert b"SHP20260510001" in self.pdf


class TestValidationPdfWithFindings:
    def setup_method(self):
        self.clean_pdf = _load_validate_export("856_clean.edi")
        self.findings_pdf = _load_validate_export("856_missing_mea.edi")

    def test_findings_pdf_larger_than_clean(self):
        # PDF with findings should be larger than clean (has findings table + chargeback table)
        assert len(self.findings_pdf) > len(self.clean_pdf)

    def test_valid_pdf(self):
        assert self.findings_pdf[:5] == b"%PDF-"


class TestValidationPdfBadDtm:
    def setup_method(self):
        self.pdf = _load_validate_export("856_bad_dtm.edi")

    def test_valid_pdf(self):
        assert self.pdf[:5] == b"%PDF-"

    def test_non_empty(self):
        assert len(self.pdf) > 1000


class TestValidationPdfWrongHLOrder:
    def setup_method(self):
        self.pdf = _load_validate_export("856_wrong_hl_order.edi")

    def test_valid_pdf(self):
        assert self.pdf[:5] == b"%PDF-"


class TestValidationPdfMissingSegment:
    def setup_method(self):
        self.pdf = _load_validate_export("856_missing_segment.edi")

    def test_valid_pdf(self):
        assert self.pdf[:5] == b"%PDF-"

    def test_larger_than_clean(self):
        clean = _load_validate_export("856_clean.edi")
        assert len(self.pdf) > len(clean)


class TestValidationPdfLabelsAssumedFees:
    """The PDF prints the same assumed fees as the page, so it carries the same
    model-assumption note and table headings (owner ruling 2026-12-06)."""

    def _chargeback_text(self):
        from src.export_validation_pdf import _build_chargeback_table

        raw = (SAMPLES / "856_bad_dtm.edi").read_text()
        result = validate_856_walmart(validate_856(parse_envelope(tokenize(raw))))
        parts = []
        for el in _build_chargeback_table(result):
            if hasattr(el, "text"):
                parts.append(el.text)
            for row in getattr(el, "_cellvalues", []):
                parts.extend(str(c.text if hasattr(c, "text") else c) for c in row)
        return " ".join(parts)

    def test_chargeback_table_says_fees_are_model_assumptions(self):
        text = self._chargeback_text()
        assert "Every fee here is a model assumption." in text
        assert "not the retailer's published fee schedule" in text
        assert "Assumed fee" in text

    def test_subtotal_row_has_no_long_dash(self):
        text = self._chargeback_text()
        assert "Subtotal: 1× per case" in text
        assert "Subtotal —" not in text
