"""
app.py — PII Sanitization Platform · Main Application
Person 1 (System Architect) — adapted to integrate:
  - Person 2: JWT auth (auth.py), bcrypt (security.py), RBAC (rbac.py), users (users.py)
  - Person 4: /api prefix, exact route names, request/response shapes frontend expects:
      • POST /api/auth/login  — JSON body {username, password}, returns {access_token, user:{...}}
      • POST /api/auth/logout
      • POST /api/scan/{id}   — JSON body {masking_mode}
      • GET  /api/result/{id} — alias for scan-result (Person 4 calls this path)
      • GET  /api/logs        — supports ?limit=N query param
      • GET  /api/logs/integrity — SHA-256 hash of log for tamper detection
      • GET  /api/logs/export    — CSV download
      • GET  /api/info           — system capability info for InfoPage
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
import os, uuid, json, csv, io, hashlib
from datetime import datetime

# ── Person 1 internal modules ─────────────────────────────────────────────────
from storage import save_upload, get_sanitized_path, list_files
from pipeline import run_pipeline
from audit_logs import log_event

# ── Person 2: auth / security / RBAC ─────────────────────────────────────────
# Replaces the old MOCK_TOKENS dict entirely.
from auth import create_access_token, verify_token
from security import verify_password
from rbac import check_role
from users import users_db          # P2's models.py → renamed to users.py

# ─────────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="PII Sanitization Platform",
    description="Detects and masks PII from structured/unstructured files",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    """Serve Person 4's frontend."""
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    with open(index_path, encoding="utf-8") as f:
        return f.read()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".sql", ".csv", ".json", ".txt", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024   # 10 MB — Person 2's requirement

# Person 4 sends Authorization: Bearer <token> header directly
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# ── Request body models ───────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str

class ScanRequest(BaseModel):
    """Person 4 sends {masking_mode} as a JSON body to /api/scan/{file_id}."""
    masking_mode: str = "redact"


# ── Helpers ───────────────────────────────────────────────────────────────────
def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Verify JWT (Person 2's auth.py) and return payload {username, role}."""
    return verify_token(token)

def validate_file(filename: str) -> str:
    ext = os.path.splitext(filename)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type '{ext}' not supported.")
    return ext


# ══════════════════════════════════════════════════════════════════════════════
# Health
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/health")
def health_check():
    return {"status": "PII Sanitizer running", "time": datetime.now().isoformat()}


# ══════════════════════════════════════════════════════════════════════════════
# Auth
# Person 4's frontend sends JSON body {username, password} to /api/auth/login
# (not OAuth2 form data — hence a separate LoginRequest model)
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/auth/login")
def login(req: LoginRequest):
    """
    JSON login endpoint.
    Person 2: bcrypt verification + JWT creation.
    Person 4 expects response: {access_token, user: {username, role}}
      → frontend does: onLogin(data.user), localStorage.setItem("pii_token", data.access_token)
    """
    user = users_db.get(req.username)

    if not user or not verify_password(req.password, user["password"]):
        log_event(req.username, "login failed - invalid credentials", "AUTH")
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"username": user["username"], "role": user["role"]})
    log_event(user["username"], "login success", "AUTH")

    return {
        "access_token": token,
        "token_type":   "bearer",
        "user": {               # Person 4: setUser(data.user) — needs username + role
            "username": user["username"],
            "role":     user["role"],
        },
    }


@app.post("/api/auth/logout")
def logout(current_user: dict = Depends(get_current_user)):
    """Stateless JWT logout — token cleared client-side by Person 4's handleLogout()."""
    log_event(current_user["username"], "logout", "AUTH")
    return {"message": "Logged out successfully"}


# ══════════════════════════════════════════════════════════════════════════════
# File routes
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Upload a file for PII scanning.
    Person 2 RBAC: admin and analyst roles.
    Person 2 size limit: 10 MB.
    """
    check_role(current_user["role"], ["admin", "analyst"])
    validate_file(file.filename)

    original_bytes = await file.read()
    if len(original_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds 10 MB limit.")

    file_id = str(uuid.uuid4())
    save_upload(file_id, file.filename, original_bytes)
    log_event(current_user["username"], f"uploaded {file.filename} | ID: {file_id}", "UPLOAD")

    return {
        "file_id":  file_id,
        "filename": file.filename,
        "status":   "uploaded",
        "message":  "File uploaded. POST /api/scan/{file_id} to begin PII detection.",
    }


@app.post("/api/scan/{file_id}")
def scan_file(
    file_id: str,
    req: ScanRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Run full PII detection + sanitization pipeline.
    Person 4 sends {masking_mode} as JSON body.
    Pipeline wires together P3's FileProcessor → P5's detect_pii → P3's PIISanitizer.
    """
    check_role(current_user["role"], ["admin", "analyst"])

    if req.masking_mode not in ("redact", "mask", "tokenize", "generalize"):
        raise HTTPException(status_code=400, detail="Invalid masking_mode.")

    try:
        result = run_pipeline(file_id, req.masking_mode)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"File ID '{file_id}' not found.")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")

    log_event(
        current_user["username"],
        f"scanned {file_id} | PII found: {result['total_pii_found']} | mode: {req.masking_mode}",
        "SCAN",
    )
    return result


@app.get("/api/result/{file_id}")       # Person 4 calls /api/result/{id}
@app.get("/api/scan-result/{file_id}")  # original path — kept for compatibility
def get_scan_result(file_id: str, current_user: dict = Depends(get_current_user)):
    """
    Retrieve scan result.
    Person 2 RBAC: admin sees full report (incl. original_text); others see sanitized only.
    """
    result_path = os.path.join("../sanitized", f"{file_id}_result.json")
    if not os.path.exists(result_path):
        raise HTTPException(status_code=404, detail="Scan result not found. Run /api/scan first.")

    with open(result_path) as f:
        result = json.load(f)

    log_event(current_user["username"], f"viewed result for {file_id}", "VIEW")

    if current_user["role"] != "admin":
        return {
            "file_id":         result["file_id"],
            "filename":        result["filename"],
            "sanitized_text":  result["sanitized_text"],
            "total_pii_found": result["total_pii_found"],
        }
    return result


@app.get("/api/download/{file_id}")
def download_sanitized(file_id: str, current_user: dict = Depends(get_current_user)):
    """Download sanitized file. Admin and analyst."""
    check_role(current_user["role"], ["admin", "analyst"])
    sanitized_path = get_sanitized_path(file_id)
    if not sanitized_path:
        raise HTTPException(status_code=404, detail="Sanitized file not found. Run /api/scan first.")
    log_event(current_user["username"], f"downloaded sanitized file {file_id}", "DOWNLOAD")
    return FileResponse(
        path=sanitized_path,
        filename=f"sanitized_{file_id}.txt",
        media_type="application/octet-stream",
    )


@app.get("/api/files")
def list_uploaded_files(current_user: dict = Depends(get_current_user)):
    """List all uploaded files. Admin only."""
    check_role(current_user["role"], ["admin"])
    return {"files": list_files()}


# ══════════════════════════════════════════════════════════════════════════════
# Audit Logs
# Person 4 calls three log endpoints: /api/logs, /api/logs/integrity, /api/logs/export
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/logs")
def view_audit_logs(
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, le=500),
):
    """View latest audit log entries. Admin and auditor (Person 2 RBAC)."""
    check_role(current_user["role"], ["admin", "auditor"])

    log_path = "../logs/audit.log"
    if not os.path.exists(log_path):
        return {"logs": []}

    with open(log_path, encoding="utf-8") as f:
        lines = f.readlines()

    return {"logs": [l.strip() for l in lines[-limit:]]}


@app.get("/api/logs/integrity")
def log_integrity(current_user: dict = Depends(get_current_user)):
    """
    SHA-256 hash of the audit log file for tamper detection.
    Person 4's LogsPage shows an integrity status banner from this response.
    """
    check_role(current_user["role"], ["admin", "auditor"])

    log_path = "../logs/audit.log"
    if not os.path.exists(log_path):
        return {"status": "ok", "hash": None, "lines": 0, "note": "Log not yet created"}

    with open(log_path, "rb") as f:
        content = f.read()

    return {
        "status": "ok",
        "hash":   hashlib.sha256(content).hexdigest(),
        "lines":  content.decode("utf-8", errors="ignore").count("\n"),
    }


@app.get("/api/logs/export")
def export_logs_csv(current_user: dict = Depends(get_current_user)):
    """
    Export audit log as CSV.
    Person 4's LogsPage triggers download via this endpoint.
    Parses "timestamp | event_type | user | action" lines into CSV rows.
    """
    check_role(current_user["role"], ["admin", "auditor"])

    log_path = "../logs/audit.log"
    if not os.path.exists(log_path):
        raise HTTPException(status_code=404, detail="No audit log found.")

    with open(log_path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["timestamp", "event_type", "user", "action"])
    for line in lines:
        parts = [p.strip() for p in line.split("|")]
        writer.writerow(parts if len(parts) == 4 else [line, "", "", ""])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit_log.csv"},
    )


# ══════════════════════════════════════════════════════════════════════════════
# Dashboard + System Info
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/dashboard")
def dashboard_stats(current_user: dict = Depends(get_current_user)):
    """Aggregate stats for Person 4's DashboardPage."""
    uploads_dir = "../uploads"
    sanitized_dir = "../sanitized"
    
    total_files_uploaded = 0
    if os.path.exists(uploads_dir):
        total_files_uploaded = len([f for f in os.listdir(uploads_dir) if os.path.isfile(os.path.join(uploads_dir, f))])

    results = []
    if os.path.exists(sanitized_dir):
        for fname in os.listdir(sanitized_dir):
            if fname.endswith("_result.json"):
                try:
                    with open(os.path.join(sanitized_dir, fname)) as f:
                        results.append(json.load(f))
                except Exception:
                    pass

    pii_breakdown: dict = {}
    for r in results:
        for ptype, items in r.get("pii_detected", {}).items():
            pii_breakdown[ptype] = pii_breakdown.get(ptype, 0) + len(items)

    total_scans_performed = len(results)
    total_pii_detected = sum(r.get("total_pii_found", 0) for r in results)
    total_sanitized_files = total_scans_performed # Assuming each scan generates a sanitized file

    return {
        "total_files_uploaded":   total_files_uploaded,
        "total_scans_performed": total_scans_performed,
        "total_pii_detected":    total_pii_detected,
        "total_sanitized_files": total_sanitized_files,
        "pii_breakdown":         pii_breakdown,
    }


@app.get("/api/info")
def system_info(current_user: dict = Depends(get_current_user)):
    """
    Live system capability report for Person 4's InfoPage.
    Shows which libraries / parsers / auth modules are available.
    Admin only.
    """
    check_role(current_user["role"], ["admin"])

    def lib_ok(name: str) -> bool:
        import importlib
        return importlib.util.find_spec(name) is not None

    parsers = {
        "PDF":       {"available": lib_ok("pdfplumber"),  "library": "pdfplumber"},
        "DOCX":      {"available": lib_ok("docx"),        "library": "python-docx"},
        "CSV":       {"available": lib_ok("pandas"),      "library": "pandas"},
        "JSON":      {"available": True,                  "library": "built-in"},
        "SQL":       {"available": True,                  "library": "built-in"},
        "TXT":       {"available": True,                  "library": "built-in"},
        "IMG (OCR)": {"available": lib_ok("pytesseract"), "library": "pytesseract"},
    }

    role_permissions = {
        "admin":   ["upload", "scan", "download", "view_logs", "view_files", "view_info"],
        "analyst": ["upload", "scan", "download"],
        "auditor": ["view_logs"],
    }

    return {
        "detection": {
            "presidio_available":    lib_ok("presidio_analyzer"),
            "spacy_available":       lib_ok("spacy"),
            "categories_supported": [
                "EMAIL", "PHONE", "PAN", "AADHAAR",
                "IP", "CREDIT_CARD", "PINCODE",
                "NAME", "CITY", "ADDRESS",
            ],
        },
        "parsers": parsers,
        "auth": {
            "jwt_library":          "python-jose",
            "token_expiry_minutes": 30,
        },
        "security": {
            "encryption_available":  lib_ok("passlib"),
            "encryption_algorithm":  "bcrypt",
            "key_derivation":        "PBKDF2",
            "rbac_roles":            ["admin", "analyst", "auditor"],
        },
        "user_permissions": role_permissions.get(current_user["role"], []),
    }
