"""
run.py — One-click launcher for PII Sanitization Platform
==========================================================
Usage:  python run.py
Opens:  http://localhost:8000
API:    http://localhost:8000/api/docs
"""

import os
import sys
import subprocess
import importlib.util

ROOT    = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(ROOT, "backend")

# ── pip packages ──────────────────────────────────────────────────────────────
REQUIRED = [
    # Person 1
    "fastapi", "uvicorn[standard]", "python-multipart",
    # Person 2
    "passlib[bcrypt]", "python-jose[cryptography]",
    # Person 3
    "pdfplumber", "python-docx", "pandas", "Pillow", "pytesseract",
    # Person 3: test file generator
    "reportlab",
    # Person 5
    "spacy",
]


def install_deps():
    print("Checking pip dependencies...")
    for pkg in REQUIRED:
        mod = pkg.split("[")[0].replace("-", "_")
        if not importlib.util.find_spec(mod):
            print(f"  Installing {pkg}...")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", pkg, "-q"],
                check=True,
            )
    print("All pip dependencies ready.\n")


def install_spacy_model():
    """Download en_core_web_sm if not already present (Person 5 requirement)."""
    try:
        import spacy
        spacy.load("en_core_web_sm")
        print("spaCy model 'en_core_web_sm' already installed.\n")
    except OSError:
        print("Downloading spaCy model 'en_core_web_sm'...")
        subprocess.run(
            [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
            check=True,
        )
        print("spaCy model ready.\n")
    except ImportError:
        pass    # spacy itself failed to install — will surface at runtime


if __name__ == "__main__":
    install_deps()
    install_spacy_model()

    print("=" * 55)
    print("  PII Sanitization Platform — Nirma Hackathon 2024")
    print("  Open: http://localhost:8000")
    print("  API:  http://localhost:8000/api/docs")
    print("=" * 55 + "\n")

    # Use subprocess.run instead of os.execvp —
    # os.execvp breaks on Windows paths that contain spaces
    os.chdir(BACKEND)
    subprocess.run(
        [sys.executable, "-m", "uvicorn", "app:app",
         "--host", "0.0.0.0", "--port", "8000", "--reload"],
        check=True,
    )
