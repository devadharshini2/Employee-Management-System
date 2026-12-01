from datetime import datetime, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt
from database import get_db
from models import User, EmployeeProfile, EmployeeLoginSession
from security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)

def authentication_error():
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                         detail="Invalid, expired, or logged-out authentication session",
                         headers={"WWW-Authenticate": "Bearer"})

def get_token_payload(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    if not credentials or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise authentication_error()
    try:
        payload = decode_access_token(credentials.credentials)
        subject = payload.get("sub")
        if payload.get("type") != "access" or not isinstance(subject, str) or not subject.isdigit() or int(subject) <= 0:
            raise authentication_error()
        return payload
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise authentication_error()

def get_current_user(payload: dict = Depends(get_token_payload), db: Session = Depends(get_db)):
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise authentication_error()
    if user.role not in ("employee", "admin"):
        raise HTTPException(status_code=403, detail="Your account does not have a valid role.")
    if user.role == "employee":
        profile = db.query(EmployeeProfile).filter(EmployeeProfile.employee_id == user.id).first()
        if profile is not None and (profile.employment_status or "").strip().lower() != "active":
            raise HTTPException(status_code=403, detail="Your employee account is inactive. Please contact the administrator.")
        token_id = payload.get("jti")
        if not isinstance(token_id, str) or not token_id:
            raise authentication_error()
        session = db.query(EmployeeLoginSession).filter(
            EmployeeLoginSession.token_id == token_id,
            EmployeeLoginSession.employee_id == user.id
        ).first()
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if not session or session.status != "Active" or session.expires_at <= now:
            raise authentication_error()
    return user

def get_current_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

def get_current_employee(current_user: User = Depends(get_current_user)):
    if current_user.role != "employee":
        raise HTTPException(status_code=403, detail="Employee access required")
    return current_user
