import os
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, Role
from app.forms import RegistrationForm, LoginForm
from app.utils.logging_utils import logger
from . import main
from .common import log_activity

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
        # Note: Need to handle path properly, perhaps import a helper or config
        # Assuming current structure relative to app root
        basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        user_dir = os.path.join(basedir, 'uploads', 'encrypted', str(user.id))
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
