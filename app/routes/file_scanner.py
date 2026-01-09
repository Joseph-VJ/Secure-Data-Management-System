import os
import json
from flask import render_template, redirect, url_for, flash, current_app, request
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models import ThreatDetection
from app.forms import FileUploadForm
from app.utils.logging_utils import logger
from app.utils.virustotal_utils import compute_file_hash, scan_file_virustotal
from app.utils.validation_utils import validate_filename
from . import main
from .common import log_activity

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
        basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        temp_dir = os.path.join(basedir, 'uploads', 'original')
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
