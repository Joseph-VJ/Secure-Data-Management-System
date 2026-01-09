from flask import render_template
from flask_login import login_required, current_user
from sqlalchemy import desc

from app.models import ThreatDetection, UserActivity
from . import main

# ===========================
# Monitoring & Logging
# ===========================

@main.route('/threat-log')
@login_required
def threat_log():
    """
    View threat detection history.
    Shows all files scanned with VirusTotal.
    """
    if current_user.is_admin():
        # Admin sees all threats
        threats = ThreatDetection.query.order_by(desc(ThreatDetection.scan_date)).all()
    else:
        # User sees only their threats
        threats = ThreatDetection.query.filter_by(user_id=current_user.id).order_by(desc(ThreatDetection.scan_date)).all()

    return render_template('threat_log.html', threats=threats)

@main.route('/user-activity')
@login_required
def user_activity():
    """
    View user activity log (audit trail).
    Admin sees all activity, users see their own.
    """
    if current_user.is_admin():
        activities = UserActivity.query.order_by(desc(UserActivity.timestamp)).limit(100).all()
    else:
        activities = UserActivity.query.filter_by(user_id=current_user.id).order_by(desc(UserActivity.timestamp)).limit(50).all()

    return render_template('user_activity.html', activities=activities)
