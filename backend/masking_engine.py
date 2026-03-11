"""
masking_engine.py — PII Masking Engine (missing module — created during integration)
Resolves: ImportError in Person 5's file_processor.py:
  from masking_engine import mask_pii

This is a thin wrapper around Person 3's PIISanitizer so Person 5's standalone
file_processor.py works without modification.
"""

from sanitizer import PIISanitizer


def mask_pii(text: str, pii_results: list, mode: str = "mask") -> str:
    """
    Mask all detected PII in text using Person 3's PIISanitizer.

    Args:
        text:        Original plain text.
        pii_results: List of dicts from Person 5's detect_pii():
                     [{"type": "EMAIL", "value": "...", "start": int, "end": int}]
        mode:        Sanitization mode — "redact" | "mask" | "tokenize" | "generalize"
                     Defaults to "mask" to match Person 3's default policy.

    Returns:
        Sanitized text string.
    """
    sanitizer = PIISanitizer()

    # Override internal policy so the caller's mode is always respected
    for key in list(sanitizer.policy.keys()):
        sanitizer.policy[key] = mode

    return sanitizer.sanitize(text, pii_results)
