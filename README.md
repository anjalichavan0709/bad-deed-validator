Bad Deed Validator
Overview

This project demonstrates how to safely combine probabilistic AI extraction with deterministic financial validation.

At Propy, an LLM cannot be blindly trusted. If an AI hallucinates a number or date on a deed, it could result in recording fraudulent transactions on-chain. This system is designed with "paranoid engineering" principles: AI assists with extraction, but deterministic code enforces financial correctness.

Architecture

The system is intentionally modular:

llm_parser.py → LLM-based structured extraction (with mock fallback)

validator.py → Deterministic financial sanity checks

enrichment.py → County lookup + tax enrichment

main.py → Orchestration layer

The workflow:

Extract structured data from messy OCR text using an LLM.

Perform strict validation checks using Python logic.

Enrich data from local reference file (counties.json).

Reject the deed if any inconsistencies are detected.

Paranoid Engineering Design
1. LLM is never trusted

The LLM only converts messy text into structured JSON.

Critical logic (dates, money validation) is implemented deterministically in Python.

If the LLM extracts incorrect numbers, the system rejects the deed.

2. Date Sanity Check

The script validates:

Date Recorded >= Date Signed

If a deed is recorded before it was signed, the system raises:

ValidationError

This prevents logically impossible blockchain records.

3. Money Consistency Check

The system compares:

Numeric amount: $1,250,000.00

Written amount: "One Million Two Hundred Thousand Dollars"

Using word2number, the words are converted into numeric form and compared.

If there is any discrepancy, the deed is rejected.

4. Fuzzy County Matching

OCR provides: "S. Clara"

The reference database contains: "Santa Clara"

We use rapidfuzz to match OCR input against counties.json entries and retrieve the correct tax rate.

This prevents reliance on AI for database linkage.

Running the Project
1. Create environment
conda create -n deedenv python=3.11
conda activate deedenv
pip install -r requirements.txt

2. Optional: Add API Key

Create a .env file:

OPENAI_API_KEY=your_key_here

If no key is provided, the system runs in deterministic mock mode.

3. Run
python main.py
Expected Output

The provided deed intentionally contains:

A recording date before signing date

A $50,000 discrepancy between digits and words

The system will reject the deed and print both validation errors.

Design Philosophy

AI is probabilistic. Financial systems must be deterministic.

This project demonstrates strict separation between:

Fuzzy extraction (LLM)

Deterministic validation (code)

The system refuses to silently correct inconsistencies. It rejects invalid data explicitly.