from flask import render_template, request, flash, redirect, url_for
from app import db
from app.utils.logging_utils import logger
from . import main

# ===========================
# Error Handlers
# ===========================

@main.app_errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    return render_template('404.html'), 404

@main.app_errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    db.session.rollback()
    logger.error(f"Internal error: {str(error)}")
    return render_template('500.html'), 500

@main.app_errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors."""
    flash('File too large. Maximum size is 300MB.', 'danger')
    return redirect(request.referrer or url_for('main.dashboard'))
