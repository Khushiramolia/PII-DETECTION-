"""
storage.py - File Storage Manager
Person 1: System Architect & Backend Lead

Handles:
- Saving uploaded files
- Saving sanitized outputs
- Saving scan result JSON
- Listing files
- Retrieving paths
"""

import os
import json
from datetime import datetime

# ─── Directory Configuration ──────────────────────────────────────────────────
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR     = os.path.join(BASE_DIR, "../uploads")
SANITIZED_DIR  = os.path.join(BASE_DIR, "../sanitized")
LOGS_DIR       = os.path.join(BASE_DIR, "../logs")

# Ensure directories exist on startup
for d in [UPLOAD_DIR, SANITIZED_DIR, LOGS_DIR]:
    os.makedirs(d, exist_ok=True)

# ─── File Registry (in-memory, backed by JSON on disk) ───────────────────────
REGISTRY_PATH = os.path.join(UPLOAD_DIR, "_registry.json")

def _load_registry() -> dict:
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r") as f:
            return json.load(f)
    return {}

def _save_registry(registry: dict):
    with open(REGISTRY_PATH, "w") as f:
        json.dump(registry, f, indent=2)


# ─── Public Functions ─────────────────────────────────────────────────────────

def save_upload(file_id: str, original_filename: str, data: bytes) -> str:
    """
    Save raw uploaded bytes to disk. Register the file in the registry.
    Returns the path where the file was saved.
    """
    ext = os.path.splitext(original_filename)[-1].lower()
    stored_filename = f"{file_id}{ext}"
    filepath = os.path.join(UPLOAD_DIR, stored_filename)

    with open(filepath, "wb") as f:
        f.write(data)

    # Register file metadata
    registry = _load_registry()
    registry[file_id] = {
        "file_id": file_id,
        "original_filename": original_filename,
        "stored_filename": stored_filename,
        "path": filepath,
        "uploaded_at": datetime.now().isoformat(),
        "size_bytes": len(data),
        "status": "uploaded"
    }
    _save_registry(registry)

    return filepath


def get_upload_path(file_id: str) -> dict | None:
    """
    Return metadata dict for an uploaded file, including its path.
    Returns None if not found.
    """
    registry = _load_registry()
    entry = registry.get(file_id)
    if not entry:
        return None
    # Normalize key name for pipeline compatibility
    return {
        "path": entry["path"],
        "filename": entry["original_filename"],
        **entry
    }


def save_sanitized_file(file_id: str, sanitized_text: str) -> str:
    """
    Save sanitized text output to disk.
    Returns path of the sanitized file.
    """
    filename = f"{file_id}_sanitized.txt"
    path = os.path.join(SANITIZED_DIR, filename)

    with open(path, "w", encoding="utf-8") as f:
        f.write(sanitized_text)

    # Update registry status
    registry = _load_registry()
    if file_id in registry:
        registry[file_id]["status"] = "sanitized"
        registry[file_id]["sanitized_path"] = path
        _save_registry(registry)

    return path


def get_sanitized_path(file_id: str) -> str | None:
    """
    Return path of the sanitized file if it exists.
    """
    path = os.path.join(SANITIZED_DIR, f"{file_id}_sanitized.txt")
    return path if os.path.exists(path) else None


def save_result(file_id: str, result: dict):
    """
    Save the full scan result as a JSON file (used by /scan-result endpoint).
    """
    result_path = os.path.join(SANITIZED_DIR, f"{file_id}_result.json")
    with open(result_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, default=str)


def list_files() -> list:
    """
    Return list of all registered files with their metadata.
    """
    registry = _load_registry()
    return list(registry.values())
