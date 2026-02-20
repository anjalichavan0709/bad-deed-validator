"""
enrichment.py

Handles deterministic data enrichment:
- County name normalization
- Fuzzy matching against reference data
- Tax rate retrieval
- Closing cost calculation
"""

import json
import logging
from typing import Dict
from rapidfuzz import process


logger = logging.getLogger(__name__)


class EnrichmentError(Exception):
    """Raised when enrichment fails."""
    pass


def _normalize_county(county_name: str) -> str:
    """
    Normalizes county string by removing punctuation and lowering case.
    Example: "S. Clara" -> "s clara"
    """
    return county_name.replace(".", "").strip().lower()


def match_county(raw_county: str, reference_file: str = "counties.json") -> Dict:
    """
    Matches raw OCR county name to reference dataset using fuzzy matching.

    Returns:
        Matching county dictionary.

    Raises:
        EnrichmentError: If no confident match is found.
    """
    try:
        with open(reference_file, "r") as f:
            counties = json.load(f)
    except Exception as e:
        raise EnrichmentError(f"Failed to load county reference file: {e}")

    normalized_input = _normalize_county(raw_county)

    county_names = [c["name"] for c in counties]

    match, score, _ = process.extractOne(
        normalized_input,
        county_names,
        score_cutoff=70
    )

    if not match:
        raise EnrichmentError(f"No confident county match found for '{raw_county}'")

    logger.info(f"Matched county '{raw_county}' → '{match}' (score={score})")

    for county in counties:
        if county["name"] == match:
            return county

    raise EnrichmentError("Unexpected enrichment failure.")


def calculate_closing_cost(amount: float, tax_rate: float) -> float:
    """
    Calculates closing cost using county tax rate.
    """
    return round(amount * tax_rate, 2)
