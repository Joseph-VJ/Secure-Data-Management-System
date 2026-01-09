"""
CyberShield Pro: Application Routes
Defines all URL endpoints and request handlers.

Security Implementations:
- CSRF protection on all forms
- Login required decorators
- Admin access control
- Activity logging
- Secure file handling
"""

import os
import json
import shutil
from datetime import datetime
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import desc

from app import db
from app.models import User, Role, UserActivity, EncryptedFile, ThreatDetection
from app.forms import (RegistrationForm, LoginForm, FileUploadForm, EncryptionForm, 
                       DecryptionForm, UserManagementForm, InputValidationTestForm)
from app.utils import (encrypt_file_chunked, decrypt_file_chunked, scan_file_virustotal,
                      compute_file_hash, sanitize_input, check_suspicious_patterns,
                      validate_filename, logger)

# Create Blueprint
main = Blueprint('main', __name__)

# ===========================
# Decorators
# ===========================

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

# ===========================
# Authentication Routes
# ===========================

@main.route('/')
def index():
    """Landing page - redirects based on authentication status."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

@main.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration endpoint.
    Implements strong password policy and input validation.
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if email already exists
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered. Please use a different email.', 'danger')
            return render_template('register.html', form=form)
        
        # Check if username already exists
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken. Please choose a different username.', 'danger')
            return render_template('register.html', form=form)
        
        # Get default user role
        user_role = Role.query.filter_by(name='user').first()
        
        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            role=user_role
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        # Create user's encrypted files directory - use absolute path
        app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        user_dir = os.path.join(app_root, 'uploads', 'encrypted', str(user.id))
        os.makedirs(user_dir, exist_ok=True)
        
        logger.info(f"New user registered: {user.username} ({user.email})")
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html', form=form)

@main.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login endpoint.
    Implements secure authentication with activity logging.
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    
    # Debug logging
    if request.method == 'POST':
        logger.info(f"LOGIN ATTEMPT - Email: {request.form.get('email')}, Form Valid: {form.validate_on_submit()}")
        if form.errors:
            logger.error(f"FORM ERRORS: {form.errors}")
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        logger.info(f"User found: {user is not None}, Password check: {user.check_password(form.password.data) if user else 'N/A'}")
        
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Account is deactivated. Please contact administrator.', 'warning')
                logger.warning(f"Inactive account login attempt: {user.email}")
                return render_template('login.html', form=form)
            
            # Successful login
            login_user(user, remember=form.remember_me.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # Log activity
            log_activity('login', f'User logged in successfully', 'info')
            logger.info(f"✓ LOGIN SUCCESSFUL: {user.username}")
            
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            # Failed login attempt
            logger.warning(f"✗ FAILED LOGIN: email={form.email.data}, IP={request.remote_addr}")
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html', form=form)

@main.route('/logout')
@login_required
def logout():
    """User logout endpoint with activity logging."""
    log_activity('logout', 'User logged out', 'info')
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.login'))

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

# ===========================
# File Scanner (VirusTotal)
# ===========================

@main.route('/file-scanner', methods=['GET', 'POST'])
@login_required
def file_scanner():
    """
    File scanner using VirusTotal API.
    Handles both small (<32MB) and large (>32MB) files.
    """
    form = FileUploadForm()
    
    if form.validate_on_submit():
        file = form.file.data
        
        if not file:
            flash('No file selected.', 'danger')
            return redirect(url_for('main.file_scanner'))
        
        # Secure filename
        filename = secure_filename(file.filename)
        
        if not validate_filename(filename):
            flash('Invalid filename. Please use only letters, numbers, and basic punctuation.', 'danger')
            return redirect(url_for('main.file_scanner'))
        
        # Save file temporarily - use absolute path
        app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        temp_dir = os.path.join(app_root, 'uploads', 'original')
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, f"{current_user.id}_{filename}")
        file.save(temp_path)
        
        try:
            file_size = os.path.getsize(temp_path)
            file_hash = compute_file_hash(temp_path)
            
            # Scan with VirusTotal
            logger.info(f"Scanning file: {filename} ({file_size} bytes)")
            scan_results = scan_file_virustotal(temp_path, current_app.config['VT_API_KEY'])
            
            # Save to database
            threat = ThreatDetection(
                user_id=current_user.id,
                filename=filename,
                file_hash=file_hash,
                file_size=file_size,
                detection_ratio=scan_results.get('detection_ratio', 'N/A'),
                threat_level=scan_results.get('threat_level', 'unknown'),
                scan_results=json.dumps(scan_results),
                action_taken='scanned'
            )
            db.session.add(threat)
            db.session.commit()
            
            # Log activity
            severity = 'critical' if scan_results.get('threat_level') == 'malicious' else 'info'
            log_activity('file_scan', f'Scanned file: {filename} - {scan_results.get("threat_level", "unknown")}', severity)
            
            # Clean up temp file
            os.remove(temp_path)
            
            return render_template('file_scanner.html', form=form, scan_results=scan_results, filename=filename)
            
        except Exception as e:
            logger.error(f"Error scanning file: {str(e)}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            flash(f'Error scanning file: {str(e)}', 'danger')
            return redirect(url_for('main.file_scanner'))
    
    return render_template('file_scanner.html', form=form)

# ===========================
# Secure Vault (Encryption)
# ===========================

@main.route('/secure-vault')
@login_required
def secure_vault():
    """
    Secure vault showing user's encrypted files.
    Demonstrates file encryption and key management.
    """
    # Get user's encrypted files
    encrypted_files = EncryptedFile.query.filter_by(user_id=current_user.id).order_by(desc(EncryptedFile.uploaded_at)).all()
    
    encryption_form = EncryptionForm()
    decryption_form = DecryptionForm()
    
    return render_template('secure_vault.html', 
                         encrypted_files=encrypted_files, 
                         encryption_form=encryption_form,
                         decryption_form=decryption_form)

def generate_default_passphrase(user_id):
    """
    Generate a default passphrase based on user ID and a secret key.
    This allows encryption without requiring the user to provide a password.
    """
    import hashlib
    secret_key = current_app.config.get('SECRET_KEY', 'default-secret-key')
    combined = f"{secret_key}-{user_id}-secure-vault-default"
    return hashlib.sha256(combined.encode()).hexdigest()[:32]

@main.route('/encrypt-file', methods=['POST'])
@login_required
def encrypt_file():
    """
    Encrypt and store file in secure vault.
    Uses AES-GCM with chunked processing for large files.
    Optional VirusTotal scan before encryption.
    Supports encryption without password using account-based default passphrase.
    """
    form = EncryptionForm()
    
    if form.validate_on_submit():
        file = form.file.data
        use_default = form.use_default_passphrase.data
        scan_before = form.scan_before_encrypt.data
        
        # Use default passphrase or user-provided one
        if use_default:
            passphrase = generate_default_passphrase(current_user.id)
        else:
            passphrase = form.passphrase.data
        
        filename = secure_filename(file.filename)
        
        if not validate_filename(filename):
            flash('Invalid filename.', 'danger')
            return redirect(url_for('main.secure_vault'))
        
        # Save temporary file - use absolute path based on app root
        app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        upload_folder = os.path.join(app_root, 'uploads')
        
        temp_dir = os.path.join(upload_folder, 'original')
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f"{current_user.id}_{filename}")
        
        file.save(temp_path)
        
        try:
            file_size = os.path.getsize(temp_path)
            
            # Optional: Scan with VirusTotal before encryption
            if scan_before:
                logger.info(f"Pre-encryption scan for: {filename}")
                scan_results = scan_file_virustotal(temp_path, current_app.config['VT_API_KEY'])
                
                if scan_results.get('threat_level') == 'malicious':
                    os.remove(temp_path)
                    flash('File appears to be malicious. Encryption aborted for security.', 'danger')
                    return redirect(url_for('main.secure_vault'))
            
            # Generate unique encrypted filename
            encrypted_filename = f"{current_user.id}_{datetime.utcnow().timestamp()}_{filename}.enc"
            
            # User's encrypted files directory
            user_dir = os.path.join(upload_folder, 'encrypted', str(current_user.id))
            os.makedirs(user_dir, exist_ok=True)
            
            encrypted_path = os.path.join(user_dir, encrypted_filename)
            
            # Encrypt file (chunked for large files)
            logger.info(f"Encrypting file: {filename} ({file_size} bytes)")
            salt, nonce = encrypt_file_chunked(temp_path, encrypted_path, passphrase)
            
            encrypted_size = os.path.getsize(encrypted_path)
            
            # Save metadata to database
            encrypted_file = EncryptedFile(
                user_id=current_user.id,
                original_filename=filename,
                encrypted_filename=encrypted_filename,
                file_size=file_size,
                encrypted_size=encrypted_size,
                file_type=os.path.splitext(filename)[1],
                salt=salt,
                nonce=nonce,
                use_default_passphrase=use_default
            )
            db.session.add(encrypted_file)
            db.session.commit()
            
            # Clean up temp file
            os.remove(temp_path)
            
            # Log activity
            encryption_type = "default passphrase" if use_default else "custom passphrase"
            log_activity('file_encrypt', f'Encrypted file: {filename} ({file_size} bytes) with {encryption_type}', 'info')
            
            if use_default:
                flash(f'File encrypted successfully without password: {filename}. You can decrypt it anytime without entering a password.', 'success')
            else:
                flash(f'File encrypted successfully: {filename}', 'success')
            
        except Exception as e:
            logger.error(f"Encryption error: {str(e)}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            flash(f'Encryption failed: {str(e)}', 'danger')
    else:
        # Form validation failed
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{error}', 'danger')
    
    return redirect(url_for('main.secure_vault'))

@main.route('/decrypt-file/<int:file_id>', methods=['POST', 'GET'])
@login_required
def decrypt_file(file_id):
    """
    Decrypt and download file from secure vault.
    Requires correct passphrase for key derivation, or uses default if file was encrypted without password.
    """
    encrypted_file = EncryptedFile.query.get_or_404(file_id)
    
    # Security check: ensure user owns the file
    if encrypted_file.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.secure_vault'))
    
    # Check if file uses default passphrase
    use_default = getattr(encrypted_file, 'use_default_passphrase', False)
    
    # If using default passphrase, no form validation needed
    if use_default:
        passphrase = generate_default_passphrase(current_user.id)
    else:
        form = DecryptionForm()
        if not form.validate_on_submit():
            return redirect(url_for('main.secure_vault'))
        passphrase = form.passphrase.data
    
    # Paths - use absolute path based on app root
    app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    upload_folder = os.path.join(app_root, 'uploads')
    
    encrypted_path = os.path.join(upload_folder, 'encrypted', 
                                 str(current_user.id), encrypted_file.encrypted_filename)
    
    temp_dir = os.path.join(upload_folder, 'original')
    os.makedirs(temp_dir, exist_ok=True)
    decrypted_path = os.path.join(temp_dir, f"decrypted_{current_user.id}_{encrypted_file.original_filename}")
    
    # Decrypt file
    logger.info(f"Decrypting file: {encrypted_file.original_filename}")
    success = decrypt_file_chunked(encrypted_path, decrypted_path, passphrase)
    
    if success:
        # Update last accessed
        encrypted_file.last_accessed = datetime.utcnow()
        db.session.commit()
        
        # Log activity
        log_activity('file_decrypt', f'Decrypted file: {encrypted_file.original_filename}', 'info')
        
        # Send file to user
        return send_file(decrypted_path, as_attachment=True, download_name=encrypted_file.original_filename)
    else:
        flash('Decryption failed. Incorrect passphrase or corrupted file.', 'danger')
    
    return redirect(url_for('main.secure_vault'))

@main.route('/delete-encrypted-file/<int:file_id>', methods=['POST'])
@login_required
def delete_encrypted_file(file_id):
    """Delete encrypted file from vault."""
    encrypted_file = EncryptedFile.query.get_or_404(file_id)
    
    # Security check
    if encrypted_file.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.secure_vault'))
    
    # Delete file from disk - use absolute path
    app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(app_root, 'uploads', 'encrypted', 
                            str(current_user.id), encrypted_file.encrypted_filename)
    
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Delete from database
    db.session.delete(encrypted_file)
    db.session.commit()
    
    log_activity('file_delete', f'Deleted encrypted file: {encrypted_file.original_filename}', 'warning')
    
    flash('File deleted successfully.', 'success')
    return redirect(url_for('main.secure_vault'))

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

# ===========================
# Vulnerabilities Demo
# ===========================

@main.route('/vulnerabilities-demo')
@login_required
def vulnerabilities_demo():
    """
    Interactive demo showing common vulnerabilities and mitigations.
    Educational page for learning about web security.
    """
    form = InputValidationTestForm()
    return render_template('vulnerabilities_demo.html', form=form)

@main.route('/api/validate-input', methods=['POST'])
@login_required
def validate_input_api():
    """
    AJAX endpoint for real-time input validation.
    Checks for suspicious patterns (XSS, SQL injection, etc.).
    """
    data = request.get_json()
    input_text = data.get('input', '')
    
    # Check for suspicious patterns
    validation_result = check_suspicious_patterns(input_text)
    
    # Sanitize input
    sanitized = sanitize_input(input_text)
    
    return jsonify({
        'safe': validation_result['safe'],
        'warnings': validation_result['warnings'],
        'sanitized': sanitized,
        'original': input_text
    })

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
            app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            user_dir = os.path.join(app_root, 'uploads', 'encrypted', str(user.id))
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
        app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        backup_path = os.path.join(app_root, 'uploads', f'backup_{datetime.utcnow().timestamp()}.json')
        
        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        log_activity('admin_backup', 'Created system backup', 'warning')
        
        return send_file(backup_path, as_attachment=True, download_name=f'cybershield_backup_{datetime.utcnow().strftime("%Y%m%d")}.json')
        
    except Exception as e:
        logger.error(f"Backup error: {str(e)}")
        flash(f'Backup failed: {str(e)}', 'danger')
        return redirect(url_for('main.admin_dashboard'))

# ===========================
# Error Handlers
# ===========================

@main.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    return render_template('404.html'), 404

@main.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    db.session.rollback()
    logger.error(f"Internal error: {str(error)}")
    return render_template('500.html'), 500

@main.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors."""
    flash('File too large. Maximum size is 300MB.', 'danger')
    return redirect(request.referrer or url_for('main.dashboard'))
