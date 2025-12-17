from flask import request
from ..extensions import db
from ..models import ActivityLog


def log_activity(action: str, details: str | None = None, user_id: int | None = None) -> None:
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    ua = request.headers.get("User-Agent")
    entry = ActivityLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip,
        user_agent=ua,
    )
    db.session.add(entry)
    db.session.commit()