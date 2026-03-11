"""
audit_logs.py — Audit Event Logger
Person 2 (Security Engineer)
  - Log path fixed: writes to ../logs/audit.log  (Person 1 reads from here)
  - Compatible with Person 1's: from audit_logs import log_event
"""

import os
import datetime

# Resolve log path relative to this file's location (backend/ → logs/audit.log)
_BASE    = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.normpath(os.path.join(_BASE, "../logs/audit.log"))


def log_event(user: str, action: str, event_type: str = "ACTION") -> None:
    """
    Append a timestamped entry to the audit log.
    Every action gets logged — Person 2's requirement.
    """
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    timestamp = datetime.datetime.now().isoformat(timespec="seconds")
    entry = f"{timestamp} | {event_type} | {user} | {action}\n"

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(entry)
