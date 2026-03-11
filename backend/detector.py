"""
detector.py — PII Detection Orchestrator
Person 5 (PII Detection AI Engineer)
  One import updated: models → ner_models  (rename to avoid P2 collision)
"""

from patterns import regex_detector
from ner_models import ner_detector, address_rule_detector   # was: from models import ...


def detect_pii(text: str) -> list:
    """
    Main PII detection engine.
    Combines regex patterns (Person 5), spaCy NER (Person 5), and address rules (Person 5).

    Input:  plain text string
    Output: list of dicts — [{"type", "value", "start", "end", "method"}, ...]
    """
    results = []
    results.extend(regex_detector(text))
    results.extend(ner_detector(text))
    results.extend(address_rule_detector(text))
    return results
