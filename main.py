"""
main.py

Main orchestration layer for the Bad Deed Validator.

Responsibilities:
1. Parse messy OCR text using LLM layer
2. Perform deterministic validation (paranoid checks)
3. Enrich county data
4. Calculate closing costs
5. Reject invalid deeds with full error visibility
"""

import logging
from typing import Dict

from llm_parser import parse_ocr_text, LLMParsingError
from validator import validate_dates, validate_amount, ValidationError
from enrichment import match_county, calculate_closing_cost, EnrichmentError


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# EXACT OCR STRING PROVIDED IN TASK
OCR_TEXT = """*** RECORDING REQ ***
Doc: DEED-TRUST-0042
County: S. Clara | State: CA
Date Signed: 2024-01-15
Date Recorded: 2024-01-10
Grantor: T.E.S.L.A. Holdings LLC
Grantee: John & Sarah Connor
Amount: $1,250,000.00 (One Million Two Hundred Thousand Dollars)
APN: 992-001-XA
Status: PRELIMINARY
*** END ***
"""


def process_deed(raw_text: str) -> None:
    """
    Main processing pipeline.
    """

    try:
        logger.info("Starting AI parsing...")
        parsed_data: Dict = parse_ocr_text(raw_text)

        logger.info("Running deterministic validation...")

        errors = []

        # Date validation
        try:
            validate_dates(
                parsed_data["date_signed"],
                parsed_data["date_recorded"]
            )
        except ValidationError as e:
            errors.append(str(e))

        # Amount validation
        try:
            validate_amount(
                parsed_data["amount_digits"],
                parsed_data["amount_words"]
            )
        except ValidationError as e:
            errors.append(str(e))

        # If any validation errors, reject deed
        if errors:
            raise ValidationError(" | ".join(errors))

        logger.info("Enriching county data...")
        county_info = match_county(parsed_data["county"])
        tax_rate = county_info["tax_rate"]

        # Extract numeric amount for cost calculation
        numeric_amount = float(
            parsed_data["amount_digits"]
            .replace("$", "")
            .replace(",", "")
        )

        closing_cost = calculate_closing_cost(numeric_amount, tax_rate)

        logger.info("Deed successfully validated and enriched.")
        logger.info(f"Closing Cost: ${closing_cost:,.2f}")

    except ValidationError as ve:
        logger.error("Validation failed.")
        logger.error(str(ve))

    except LLMParsingError as le:
        logger.error("LLM parsing failed.")
        logger.error(str(le))

    except EnrichmentError as ee:
        logger.error("Enrichment failed.")
        logger.error(str(ee))

    except Exception as e:
        logger.error("Unexpected failure.")
        logger.error(str(e))


if __name__ == "__main__":
    process_deed(OCR_TEXT)
