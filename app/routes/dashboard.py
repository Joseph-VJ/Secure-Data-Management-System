from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import desc

from app.models import UserActivity, EncryptedFile, ThreatDetection, User
from . import main
from .common import admin_required

# ===========================
# Dashboard Routes
# ===========================

@main.route('/dashboard')
@login_required
def dashboard():
    """
    User dashboard showing overview and recent activity.
    Different views for admin vs regular users.
    """
    if current_user.is_admin():
        return redirect(url_for('main.admin_dashboard'))

    # Get user statistics
    encrypted_files_count = EncryptedFile.query.filter_by(user_id=current_user.id).count()
    threat_scans_count = ThreatDetection.query.filter_by(user_id=current_user.id).count()
    recent_activities = UserActivity.query.filter_by(user_id=current_user.id).order_by(desc(UserActivity.timestamp)).limit(5).all()

    # Get recent threats
    recent_threats = ThreatDetection.query.filter_by(user_id=current_user.id).order_by(desc(ThreatDetection.scan_date)).limit(3).all()

    return render_template('dashboard.html',
                         encrypted_files_count=encrypted_files_count,
                         threat_scans_count=threat_scans_count,
                         recent_activities=recent_activities,
                         recent_threats=recent_threats)

@main.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    """
    Admin dashboard with system-wide statistics.
    Demonstrates administrative monitoring capabilities.
    """
    # System statistics
    total_users = User.query.count()
    total_files = EncryptedFile.query.count()
    total_scans = ThreatDetection.query.count()

    # Security statistics
    malicious_files = ThreatDetection.query.filter_by(threat_level='malicious').count()
    suspicious_files = ThreatDetection.query.filter_by(threat_level='suspicious').count()

    # Recent activity across all users
    recent_activities = UserActivity.query.order_by(desc(UserActivity.timestamp)).limit(10).all()

    # Recent threats
    recent_threats = ThreatDetection.query.order_by(desc(ThreatDetection.scan_date)).limit(5).all()

    # User list for management
    users = User.query.all()

    return render_template('admin_dashboard.html',
                         total_users=total_users,
                         total_files=total_files,
                         total_scans=total_scans,
                         malicious_files=malicious_files,
                         suspicious_files=suspicious_files,
                         recent_activities=recent_activities,
                         recent_threats=recent_threats,
                         users=users)
