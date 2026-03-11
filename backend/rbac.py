from fastapi import HTTPException
from audit_logs import log_event

def check_role(user_role, allowed_roles):

    if user_role not in allowed_roles:
        log_event(user_role, "unauthorized access attempt")
        raise HTTPException(status_code=403, detail="Access Denied")
    