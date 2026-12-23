"""One plain-English sentence for each rule the 856 validator can raise.

The validator's own message names the segment and element, which is what the
person fixing the file needs. This sentence says the same thing for a reader
who does not know X12. Every rule_id in validate_856*.py has an entry; a test
keeps the two in step.
"""

PLAIN_ENGLISH: dict[str, str] = {
    # The wrapper around the document
    "no_transaction_set": "The file has its outer wrapper but no ship notice inside it.",
    "wrong_transaction_type": "This is not a ship notice. The file says it is a different kind of document.",
    "wrong_gs_functional_id": "The group header labels this as something other than a ship notice.",
    "isa_iea_mismatch": "The first and last lines of the file carry different control numbers. They must match.",
    "gs_ge_mismatch": "The group's opening and closing lines carry different control numbers. They must match.",
    "st_se_mismatch": "The document's opening and closing lines carry different control numbers. They must match.",
    "se_count_mismatch": "The closing line states how many lines the document has, and that count is wrong.",
    "se_count_nonnumeric": "The closing line's count of lines is not a number.",
    # The opening line of the ship notice
    "missing_bsn": "The line that starts every ship notice is missing: the one with the shipment number, date and time.",
    "missing_bsn_shipment_id": "The ship notice has no shipment number.",
    "invalid_bsn_purpose": "The code that says what this ship notice is for, such as a new notice or a replacement, is not one the standard allows.",
    "retailer_bsn_purpose_not_accepted": "The purpose code is a real one, but this trading partner does not accept it.",
    "invalid_bsn_date": "The ship notice's own date is not written as eight digits: year, month, day. Example: 20260510.",
    "invalid_bsn_time": "The ship notice's time is not written as digits for hours and minutes. Example: 1430.",
    # Dates and references
    "invalid_dtm_date": "A date in the ship notice is written with slashes, dashes or a two-digit year. It must be eight digits: year, month, day.",
    "missing_ship_date": "The ship notice does not say when the shipment left.",
    "missing_po_reference": "The ship notice does not name the purchase order it ships against.",
    "missing_ship_to": "The ship notice does not say where the shipment is going.",
    "missing_carrier": "The ship notice does not name the carrier.",
    "invalid_transport_method": "The code for how the shipment travels is not one the standard allows.",
    # The levels: shipment, order, pallet, carton, item
    "no_hl_loops": "The ship notice has no levels in it: no shipment, order, pallet, carton or item.",
    "no_shipment_hl": "The ship notice has no shipment level, which is the top of its structure.",
    "missing_hl_id": "One level of the shipment has no ID number.",
    "duplicate_hl_id": "Two levels of the shipment share one ID number. Each needs its own.",
    "hl_parent_not_found": "One level points to a parent level that is not in the file.",
    "unknown_hl_level": "One level uses a level code the standard does not define.",
    "wrong_hl_hierarchy": "The levels are nested in an order this trading partner does not accept.",
    # Labels, quantities and weights
    "missing_sscc18": "A pallet or carton has no label number. Each needs its SSCC, the 18-digit number in the barcode on its label.",
    "invalid_sscc18_format": "A pallet or carton label number is the wrong length. An SSCC is exactly 18 digits.",
    "invalid_man_qualifier": "The label number is marked as a kind of number this trading partner does not accept.",
    "invalid_sn1_quantity": "A shipped quantity is not a valid number.",
    "missing_sn1_uom": "A shipped quantity has no unit, such as cases or each.",
    "missing_catch_weight": "An item sold by weight has no actual weight on the ship notice.",
}


def plain_english(rule_id: str) -> str:
    """The plain-English sentence for a rule, or an empty string if there is none."""
    return PLAIN_ENGLISH.get(rule_id, "")
