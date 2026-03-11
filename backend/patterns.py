import re

REGEX_PATTERNS = {

    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",

    "PHONE": r"(\+91[\-\s]?)?[6-9]\d{9}",

    "PAN": r"[A-Z]{5}[0-9]{4}[A-Z]",

    "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",

    "IP": r"\b\d{1,3}(?:\.\d{1,3}){3}\b",

    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",

    "PINCODE": r"\b\d{6}\b"
}


def regex_detector(text):

    results = []

    for entity, pattern in REGEX_PATTERNS.items():

        for match in re.finditer(pattern, text):

            results.append({
                "type": entity,
                "value": match.group(),
                "start": match.start(),
                "end": match.end(),
                "method": "regex"
            })

    return results