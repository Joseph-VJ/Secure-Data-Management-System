from flask import render_template, request, jsonify
from flask_login import login_required

from app.forms import InputValidationTestForm
from app.utils.validation_utils import check_suspicious_patterns, sanitize_input
from . import main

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
