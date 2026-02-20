"""
llm_parser.py

Handles fuzzy AI-based parsing of messy OCR text.
Supports dual-mode:
- Real OpenAI API if key is available
- Deterministic mock fallback if not
"""

import os
import json
import logging
from typing import Dict

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")


class LLMParsingError(Exception):
    """Raised when LLM parsing fails."""
    pass


def _mock_parse() -> Dict:
    """
    Deterministic mock response for offline testing.
    Mirrors expected LLM output.
    """
    logger.info("Using MOCK LLM parser (no API key detected).")

    return {
        "doc_id": "DEED-TRUST-0042",
        "county": "S. Clara",
        "state": "CA",
        "date_signed": "2024-01-15",
        "date_recorded": "2024-01-10",
        "grantor": "T.E.S.L.A. Holdings LLC",
        "grantee": "John & Sarah Connor",
        "amount_digits": "$1,250,000.00",
        "amount_words": "One Million Two Hundred Thousand Dollars",
        "apn": "992-001-XA",
        "status": "PRELIMINARY"
    }


def parse_ocr_text(raw_text: str) -> Dict:
    """
    Extract structured deed data from OCR text.
    Uses OpenAI if API key exists, otherwise falls back to mock.
    """

    if not API_KEY:
        return _mock_parse()

    try:
        from openai import OpenAI

        client = OpenAI(api_key=API_KEY)

        prompt = f"""
        Extract the following fields from the deed text below.
        Return STRICT JSON only.

        Required fields:
        - doc_id
        - county
        - state
        - date_signed
        - date_recorded
        - grantor
        - grantee
        - amount_digits
        - amount_words
        - apn
        - status

        Deed Text:
        {raw_text}
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0,
            messages=[
                {"role": "system", "content": "You are a strict JSON extraction engine."},
                {"role": "user", "content": prompt},
            ],
        )

        content = response.choices[0].message.content
        parsed = json.loads(content)

        logger.info("LLM parsing successful.")
        return parsed

    except json.JSONDecodeError:
        raise LLMParsingError("LLM did not return valid JSON.")

    except Exception as e:
        raise LLMParsingError(f"LLM parsing failed: {e}")
