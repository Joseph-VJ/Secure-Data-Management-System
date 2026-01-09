import os
import shutil
import json
from datetime import datetime
from flask import render_template, redirect, url_for, flash, send_file
from flask_login import login_required, current_user

from app import db
from app.models import User, Role, EncryptedFile, ThreatDetection
from app.forms import UserManagementForm
from app.utils.logging_utils import logger
from . import main
from .common import admin_required, log_activity

# ===========================
# Admin Functions
# ===========================

@main.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """Admin user management page."""
    users = User.query.all()
    form = UserManagementForm()

    # Populate user choices
    form.user_id.choices = [(u.id, f"{u.username} ({u.email})") for u in users]

    return render_template('admin_users.html', users=users, form=form)

@main.route('/admin/manage-user', methods=['POST'])
@login_required
@admin_required
def manage_user():
    """Execute admin action on user account."""
    form = UserManagementForm()

    users = User.query.all()
    form.user_id.choices = [(u.id, f"{u.username} ({u.email})") for u in users]

    if form.validate_on_submit():
        user = User.query.get(form.user_id.data)
        action = form.action.data

        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('main.admin_users'))

        # Prevent admin from modifying their own account
        if user.id == current_user.id:
            flash('You cannot modify your own account.', 'warning')
            return redirect(url_for('main.admin_users'))

        if action == 'activate':
            user.is_active = True
            flash(f'User {user.username} activated.', 'success')

        elif action == 'deactivate':
            user.is_active = False
            flash(f'User {user.username} deactivated.', 'success')

        elif action == 'make_admin':
            admin_role = Role.query.filter_by(name='admin').first()
            user.role = admin_role
            flash(f'User {user.username} promoted to admin.', 'success')

        elif action == 'make_user':
            user_role = Role.query.filter_by(name='user').first()
            user.role = user_role
            flash(f'User {user.username} changed to regular user.', 'success')

        elif action == 'delete':
            # Delete user's files - use absolute path
            basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            user_dir = os.path.join(basedir, 'uploads', 'encrypted', str(user.id))
            if os.path.exists(user_dir):
                shutil.rmtree(user_dir)

            db.session.delete(user)
            flash(f'User {user.username} deleted.', 'success')

        db.session.commit()
        log_activity('admin_action', f'Admin action: {action} on user {user.username}', 'warning')

    return redirect(url_for('main.admin_users'))

@main.route('/admin/backup')
@login_required
@admin_required
def admin_backup():
    """
    Create system backup (database + encrypted files).
    Returns JSON file with database export.
    """
    try:
        # Export database to JSON
        backup_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'users': [],
            'encrypted_files': [],
            'threat_detections': [],
            'activities': []
        }

        # Export users
        for user in User.query.all():
            backup_data['users'].append({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'password_hash': user.password_hash,
                'role': user.role.name if user.role else None,
                'is_active': user.is_active,
                'created_at': user.created_at.isoformat() if user.created_at else None
            })

        # Export encrypted files metadata
        for ef in EncryptedFile.query.all():
            backup_data['encrypted_files'].append({
                'id': ef.id,
                'user_id': ef.user_id,
                'original_filename': ef.original_filename,
                'encrypted_filename': ef.encrypted_filename,
                'file_size': ef.file_size,
                'uploaded_at': ef.uploaded_at.isoformat() if ef.uploaded_at else None
            })

        # Export threat detections
        for threat in ThreatDetection.query.all():
            backup_data['threat_detections'].append({
                'id': threat.id,
                'user_id': threat.user_id,
                'filename': threat.filename,
                'file_hash': threat.file_hash,
                'detection_ratio': threat.detection_ratio,
                'threat_level': threat.threat_level,
                'scan_date': threat.scan_date.isoformat() if threat.scan_date else None
            })

        # Save to temp file - use absolute path
        basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        backup_path = os.path.join(basedir, 'uploads', f'backup_{datetime.utcnow().timestamp()}.json')

        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)

        log_activity('admin_backup', 'Created system backup', 'warning')

        return send_file(backup_path, as_attachment=True, download_name=f'cybershield_backup_{datetime.utcnow().strftime("%Y%m%d")}.json')

    except Exception as e:
        logger.error(f"Backup error: {str(e)}")
        flash(f'Backup failed: {str(e)}', 'danger')
        return redirect(url_for('main.admin_dashboard'))
