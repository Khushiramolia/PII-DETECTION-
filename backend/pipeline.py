"""
pipeline.py — Core Orchestration Pipeline
Person 1 (System Architect) — adapted to integrate:
  - Person 3: FileProcessor class  (replaces flat extract_text stub)
  - Person 3: PIISanitizer class   (replaces flat sanitize_text stub, mode passthrough fixed)
  - Person 5: detect_pii()         (returns list-of-dicts; adapter converts for pipeline)

Key adapter logic lives here so teammates' modules stay untouched.
"""

import os
import json
from datetime import datetime
from storage import get_upload_path, save_result, save_sanitized_file


# ══════════════════════════════════════════════════════════════════════════════
# Adapter 1 — Person 3: File Extraction
# P3 built a FileProcessor class; P1's pipeline expects extract_text(filepath)->str
# ══════════════════════════════════════════════════════════════════════════════
try:
    from file_processor import FileProcessor as _FP
    _fp_instance = _FP()

    def extract_text(filepath: str) -> str:
        """Adapter: unwrap P3's FileProcessor result dict to plain text string."""
        result = _fp_instance.process_file(filepath)
        if result.get("error"):
            raise ValueError(f"File extraction error: {result['error']}")
        return result.get("text", "")

except ImportError:
    def extract_text(filepath: str) -> str:
        """Fallback stub if Person 3's module is unavailable."""
        with open(filepath, "r", errors="ignore") as f:
            return f.read()


# ══════════════════════════════════════════════════════════════════════════════
# Adapter 2 — Person 5: PII Detection
# P5's detect_pii() returns: [{"type": "EMAIL", "value": "...", "start": int, ...}]
# Pipeline needs two formats:
#   • pii_list  → list-of-dicts  (passed directly to P3's PIISanitizer.sanitize)
#   • pii_dict  → {type_lower: [values]}  (stored in result JSON for dashboard/report)
# ══════════════════════════════════════════════════════════════════════════════
try:
    from detector import detect_pii as _detect_raw

    def detect_pii(text: str) -> tuple[list, dict]:
        """
        Adapter: run P5's detector and return both formats.
        Returns (pii_list, pii_dict).
        """
        pii_list = _detect_raw(text)

        # Deduplicate by (type, value) to avoid inflated counts
        seen = set()
        deduped = []
        for item in pii_list:
            key = (item["type"], item["value"])
            if key not in seen:
                seen.add(key)
                deduped.append(item)

        # Build dict format for result report
        pii_dict: dict[str, list] = {}
        for item in deduped:
            k = item["type"].lower()
            pii_dict.setdefault(k, []).append(item["value"])

        return deduped, pii_dict

except ImportError:
    def detect_pii(text: str) -> tuple[list, dict]:
        """Fallback stub: basic regex detection if Person 5's module is unavailable."""
        import re
        patterns = {
            "EMAIL":   r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-z]{2,}",
            "PHONE":   r"\b[6-9]\d{9}\b",
            "AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",
            "PAN":     r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        }
        pii_list, pii_dict = [], {}
        for ptype, pattern in patterns.items():
            for m in re.finditer(pattern, text):
                pii_list.append({"type": ptype, "value": m.group(),
                                  "start": m.start(), "end": m.end(), "method": "regex"})
                pii_dict.setdefault(ptype.lower(), []).append(m.group())
        return pii_list, pii_dict


# ══════════════════════════════════════════════════════════════════════════════
# Adapter 3 — Person 3: Sanitization
# P3's PIISanitizer has a hardcoded internal policy dict.
# Fix: override ALL policy keys to the user's chosen masking_mode at runtime.
# P3's sanitize() expects list-of-dicts (same format P5 produces) — compatible.
# ══════════════════════════════════════════════════════════════════════════════
try:
    from sanitizer import PIISanitizer as _Sanitizer

    def sanitize_text(text: str, pii_list: list, mode: str = "redact") -> str:
        """
        Adapter: instantiate P3's PIISanitizer and override its policy
        to respect the user's chosen masking_mode from the API request.
        """
        s = _Sanitizer()
        # Override every policy entry so the user's chosen mode is always respected
        for key in list(s.policy.keys()):
            s.policy[key] = mode
        # Also set a default for PII types not in P3's policy (NAME, CITY, ADDRESS from P5)
        s.policy.setdefault("NAME",    mode)
        s.policy.setdefault("CITY",    mode)
        s.policy.setdefault("ADDRESS", mode)
        return s.sanitize(text, pii_list)

except ImportError:
    def sanitize_text(text: str, pii_list: list, mode: str = "redact") -> str:
        """Fallback stub if Person 3's sanitizer is unavailable."""
        result = text
        for item in pii_list:
            val = item["value"]
            ptype = item["type"]
            if mode == "redact":
                replacement = f"[{ptype}_REDACTED]"
            elif mode == "mask":
                replacement = val[0] + "*" * (len(val) - 2) + val[-1] if len(val) > 2 else "***"
            elif mode == "tokenize":
                replacement = f"{ptype}_TOKEN"
            else:
                replacement = f"[{ptype}_REDACTED]"
            result = result.replace(val, replacement)
        return result


# ══════════════════════════════════════════════════════════════════════════════
# Main Pipeline
# ══════════════════════════════════════════════════════════════════════════════

def run_pipeline(file_id: str, masking_mode: str = "redact") -> dict:
    """
    Full pipeline: locate → extract → detect → sanitize → save → return result dict.
    Called by app.py's /api/scan/{file_id} endpoint.
    """

    # ── Step 1: Locate upload ─────────────────────────────────────────────────
    upload_info = get_upload_path(file_id)
    if not upload_info:
        raise FileNotFoundError(f"No file found for ID: {file_id}")

    filepath = upload_info["path"]
    filename = upload_info["filename"]
    print(f"[Pipeline] Processing: {filename} ({file_id})")

    # ── Step 2: Extract text  (P3's FileProcessor via adapter) ───────────────
    print("[Pipeline] Extracting text…")
    raw_text = extract_text(filepath)
    if not raw_text.strip():
        raise ValueError("No text could be extracted from the file.")

    # ── Step 3: Detect PII  (P5's detector via adapter) ──────────────────────
    print("[Pipeline] Running PII detection…")
    pii_list, pii_dict = detect_pii(raw_text)
    total_pii = len(pii_list)
    print(f"[Pipeline] PII found: {total_pii} items across {len(pii_dict)} categories")

    # ── Step 4: Sanitize  (P3's PIISanitizer via adapter, mode injected) ─────
    print(f"[Pipeline] Sanitizing with mode: {masking_mode}")
    sanitized_text = sanitize_text(raw_text, pii_list, masking_mode)

    # ── Step 5: Persist ───────────────────────────────────────────────────────
    save_sanitized_file(file_id, sanitized_text)

    result = {
        "file_id":        file_id,
        "filename":       filename,
        "processed_at":   datetime.now().isoformat(),
        "masking_mode":   masking_mode,
        "total_pii_found": total_pii,
        "pii_detected":   pii_dict,          # dict format for dashboard
        "pii_entities":   pii_list,          # full entity list (admin only via app.py)
        "original_text":  raw_text,          # filtered out for non-admin in app.py
        "sanitized_text": sanitized_text,
        "status":         "success",
    }

    save_result(file_id, result)
    print(f"[Pipeline] Done. Result saved for {file_id}")
    return result
