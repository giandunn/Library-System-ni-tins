from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Role

auth_bp = Blueprint('auth', __name__)
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            # Only enforce approval for non-admins
            if user.role != Role.ADMIN and not user.is_approved:
                flash('Your account is awaiting admin approval.', 'warning')
                return redirect(url_for('auth.login'))

            login_user(user)

            # Redirect by role
            if user.role == Role.ADMIN:
                return redirect(url_for('admin.dashboard'))
            elif user.role == Role.LIBRARIAN:
                return redirect(url_for('librarian.dashboard'))
            elif user.role == Role.STUDENT:
                return redirect(url_for('student.homepage'))
            else:
                return redirect(url_for('home'))

        flash('Invalid credentials', 'danger')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', Role.STUDENT)

        if not email or not password:
            flash('Email and password are required', 'warning')
            return redirect(url_for('auth.register'))

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash('Email already registered', 'warning')
            return redirect(url_for('auth.register'))

        hashed_pw = generate_password_hash(password)

        # Admin accounts are auto-approved, others require approval
        is_approved = True if role == Role.ADMIN else False

        new_user = User(email=email, password_hash=hashed_pw, role=role, is_approved=is_approved)
        db.session.add(new_user)
        db.session.commit()

        if role == Role.ADMIN:
            flash('Admin account created successfully. You can log in now.', 'success')
        else:
            flash('Account created. Awaiting admin approval.', 'info')

        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('auth.login'))