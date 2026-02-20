"""
validator.py

Deterministic validation layer for deed processing.
This module performs strict financial and logical validation.
No AI logic is trusted here.
"""

import re
from datetime import datetime
from typing import Final
from word2number import w2n


DATE_FORMAT: Final[str] = "%Y-%m-%d"


class ValidationError(Exception):
    """Raised when deed validation fails."""
    pass


def validate_dates(date_signed: str, date_recorded: str) -> None:
    """
    Validates that the recorded date is not before the signed date.

    Raises:
        ValidationError: If chronological order is invalid.
    """
    try:
        signed = datetime.strptime(date_signed, DATE_FORMAT)
        recorded = datetime.strptime(date_recorded, DATE_FORMAT)
    except ValueError:
        raise ValidationError("Invalid date format. Expected YYYY-MM-DD.")

    if recorded < signed:
        raise ValidationError(
            f"Recorded date ({date_recorded}) cannot be before signed date ({date_signed})."
        )


def _clean_amount(amount_str: str) -> float:
    """
    Removes currency symbols and commas from amount string.
    """
    cleaned = re.sub(r"[^\d.]", "", amount_str)
    return float(cleaned)


def validate_amount(amount_digits: str, amount_words: str) -> None:
    """
    Validates that numeric and written amounts match exactly.

    Raises:
        ValidationError: If there is a discrepancy.
    """
    digits_value = _clean_amount(amount_digits)

    # Remove the word "dollars" if present
    amount_words = amount_words.lower().replace("dollars", "").strip()

    words_value = w2n.word_to_num(amount_words)

    if digits_value != words_value:
        raise ValidationError(
            f"Amount mismatch: digits={digits_value}, words={words_value}"
        )
