"""Walmart-specific 856 ASN validation (layer 3).

Uses the shared retailer validation framework with assumed per-unit
chargeback fees and strict S→O→T→P→I hierarchy.
"""

from __future__ import annotations

from src.validate_856 import ValidationResult
from src.validate_856_common import RetailerConfig, run_retailer_checks, validate_sscc18

# Fees are model assumptions: assumed per-unit rates, not the retailer's
# published fee schedule. No source is cited for them (owner ruling
# 2026-12-06); the page and PDF label them as assumptions. The model:
#   - ASN defects (missing / late): flat $25 per PO.
#   - Labeling/barcode defects: $1 per case.
#   - Catch-weight data errors: $1 per affected item.
# Not modeled: any per-event administrative fee or OTIF program fine, so a
# per-unit subtotal is not the full exposure.
_FEES = {
    "missing_asn": {"fee": 25.00, "per": "PO"},
    "late_asn": {"fee": 25.00, "per": "PO"},
    "missing_sscc18": {"fee": 1.00, "per": "case"},
    "invalid_sscc18_format": {"fee": 1.00, "per": "case"},
    "wrong_hl_hierarchy": {"fee": 0.00, "per": "document"},
    "missing_catch_weight": {"fee": 1.00, "per": "item"},
    "missing_po_reference": {"fee": 0.00, "per": "order"},
    "missing_ship_to": {"fee": 0.00, "per": "document"},
    "missing_ship_date": {"fee": 0.00, "per": "document"},
    "missing_carrier": {"fee": 0.00, "per": "document"},
}

_CONFIG = RetailerConfig(
    name="Walmart",
    fees=_FEES,
    # Walmart accepts Original, Cancellation, Replace (rules/walmart_856.yaml).
    allowed_bsn_purpose_codes={"00", "01", "05"},
)


def validate_856_walmart(result: ValidationResult) -> ValidationResult:
    """Add Walmart-specific validation findings to an existing ValidationResult."""
    return run_retailer_checks(result, _CONFIG)
