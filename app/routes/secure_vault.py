import os
import hashlib
from datetime import datetime
from flask import render_template, redirect, url_for, flash, current_app, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import desc

from app import db
from app.models import EncryptedFile
from app.forms import EncryptionForm, DecryptionForm
from app.utils.logging_utils import logger
from app.utils.crypto_utils import encrypt_file_chunked, decrypt_file_chunked
from app.utils.virustotal_utils import scan_file_virustotal
from app.utils.validation_utils import validate_filename
from . import main
from .common import log_activity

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
        basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        upload_folder = os.path.join(basedir, 'uploads')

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
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    upload_folder = os.path.join(basedir, 'uploads')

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
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    file_path = os.path.join(basedir, 'uploads', 'encrypted',
                            str(current_user.id), encrypted_file.encrypted_filename)

    if os.path.exists(file_path):
        os.remove(file_path)

    # Delete from database
    db.session.delete(encrypted_file)
    db.session.commit()

    log_activity('file_delete', f'Deleted encrypted file: {encrypted_file.original_filename}', 'warning')

    flash('File deleted successfully.', 'success')
    return redirect(url_for('main.secure_vault'))
