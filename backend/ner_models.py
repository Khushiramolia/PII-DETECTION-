"""
ner_models.py — spaCy NER + Address Rule Detectors
Person 5 (PII Detection AI Engineer) — renamed from models.py
  Renamed to ner_models.py to avoid collision with Person 2's models.py (users_db).
  Person 5's detector.py imports: from ner_models import ner_detector, address_rule_detector

Requires:  pip install spacy && python -m spacy download en_core_web_sm
           (added to run.py's install_deps by Person 1)
"""

import spacy

nlp = spacy.load("en_core_web_sm")

INDIAN_ADDRESS_KEYWORDS = [
    "road", "street", "nagar", "society", "sector", "colony",
    "layout", "avenue", "lane", "marg", "chowk",
]


def ner_detector(text: str) -> list:
    """Detect PERSON names and GPE/LOC city entities via spaCy NER."""
    doc     = nlp(text)
    results = []

    for ent in doc.ents:
        if ent.label_ == "PERSON":
            results.append({
                "type":   "NAME",
                "value":  ent.text,
                "start":  ent.start_char,
                "end":    ent.end_char,
                "method": "spacy",
            })

        elif ent.label_ in ("GPE", "LOC"):
            results.append({
                "type":   "CITY",
                "value":  ent.text,
                "start":  ent.start_char,
                "end":    ent.end_char,
                "method": "spacy",
            })

    return results


def address_rule_detector(text: str) -> list:
    """Detect Indian address keywords using rule-based matching."""
    results = []
    words   = text.split()

    for word in words:
        if word.lower() in INDIAN_ADDRESS_KEYWORDS:
            start = text.find(word)
            results.append({
                "type":   "ADDRESS",
                "value":  word,
                "start":  start,
                "end":    start + len(word),
                "method": "rule",
            })

    return results
