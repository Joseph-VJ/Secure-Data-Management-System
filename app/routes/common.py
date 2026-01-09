from functools import wraps
from flask import flash, redirect, url_for, request
from flask_login import current_user
from app import db
from app.models import UserActivity
from app.utils.logging_utils import logger

def admin_required(f):
    """
    Decorator to restrict access to admin users only.
    Demonstrates role-based access control (RBAC).
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def log_activity(activity_type, description, severity='info'):
    """
    Helper function to log user activities.
    Creates audit trail for security monitoring.
    """
    if current_user.is_authenticated:
        activity = UserActivity(
            user_id=current_user.id,
            activity_type=activity_type,
            description=description,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string[:255],
            severity=severity
        )
        db.session.add(activity)
        db.session.commit()
