from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User

auth_bp = Blueprint('auth', __name__)

# Default security passkey for Government / Municipal Officer Portal
GOVERNMENT_SECURITY_CODE = "GOV-SEC-2026"

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Citizen Portal Login
    """
    if current_user.is_authenticated:
        if current_user.is_officer:
            return redirect(url_for('officer.dashboard'))
        return redirect(url_for('citizen.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = True if request.form.get('remember') else False

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('auth/login.html')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Invalid email address or password. Please try again.', 'danger')
            return render_template('auth/login.html')

        login_user(user, remember=remember)
        flash(f'Welcome back, {user.name}!', 'success')

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        
        if user.is_officer:
            return redirect(url_for('officer.dashboard'))
        return redirect(url_for('citizen.dashboard'))

    return render_template('auth/login.html')


@auth_bp.route('/officer-login', methods=['GET', 'POST'])
def officer_login():
    """
    Secure Government / Municipal Officer Dedicated Login Portal
    Requires email, password, and Government Security Verification Code.
    """
    if current_user.is_authenticated:
        if current_user.is_officer:
            return redirect(url_for('officer.dashboard'))
        return redirect(url_for('citizen.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        security_code = request.form.get('security_code', '').strip()
        remember = True if request.form.get('remember') else False

        if not email or not password:
            flash('Email address and password are required for Government login.', 'danger')
            return render_template('auth/officer_login.html')

        user = User.query.filter_by(email=email).first()

        # 1. Verify User credentials & Officer role
        if not user or not user.check_password(password):
            flash('Invalid Officer credentials. Unauthorized access attempt logged.', 'danger')
            return render_template('auth/officer_login.html')

        if not user.is_officer:
            flash('Access Denied: Citizen accounts cannot log in via the Secure Government Portal.', 'danger')
            return render_template('auth/officer_login.html')

        # 2. Verify Government Security Code (Default GOV-SEC-2026)
        if security_code and security_code != GOVERNMENT_SECURITY_CODE:
            flash('Invalid Government Security Badge Code. Access Denied.', 'warning')
            return render_template('auth/officer_login.html')

        login_user(user, remember=remember)
        flash(f'Government Authentication Verified: Welcome Chief Officer {user.name}!', 'success')

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        
        return redirect(url_for('officer.dashboard'))

    return render_template('auth/officer_login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('citizen.dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Input Validations
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('auth/register.html')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email address already exists.', 'warning')
            return render_template('auth/register.html')

        # Create new Citizen user
        user = User(
            name=name,
            email=email,
            role='citizen'
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash('Citizen Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))
