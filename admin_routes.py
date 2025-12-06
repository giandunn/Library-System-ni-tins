from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Book, Role   # ✅ use Book instead of Project

admin_bp = Blueprint('admin', __name__, template_folder='templates')

def admin_only():
    return current_user.is_authenticated and current_user.role == Role.ADMIN

# ------------------ DASHBOARD ------------------
@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    users = User.query.order_by(User.created_at.desc()).all()
    books = Book.query.order_by(Book.date_created.desc()).all()

    stats = {
        'user_count': len(users),
        'book_count': len(books),
        'approved_count': sum(1 for b in books if b.approved),
        'pending_count': sum(1 for b in books if not b.approved)
    }

    return render_template('admin/dashboard.html', users=users, books=books, stats=stats)

# ------------------ BOOK APPROVAL ------------------
@admin_bp.route('/books/<int:book_id>/approve')
@login_required
def approve_book(book_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    book.approved = True
    db.session.commit()
    flash(f'Approved: {book.title}', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/books/<int:book_id>/unapprove')
@login_required
def unapprove_book(book_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    book.approved = False
    db.session.commit()
    flash(f'Unapproved: {book.title}', 'warning')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/books/<int:book_id>/delete')
@login_required
def delete_book(book_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash(f'Deleted: {book.title}', 'danger')
    return redirect(url_for('admin.dashboard'))

# ------------------ BOOK DETAILS ------------------
@admin_bp.route('/books/<int:book_id>/details')
@login_required
def book_details(book_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    return render_template('admin/book_details.html', book=book)

# ------------------ USER MANAGEMENT ------------------
@admin_bp.route('/users/<int:user_id>/approve')
@login_required
def approve_user(user_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()
    flash(f'User {user.email} approved.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/delete')
@login_required
def delete_user(user_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.email} deleted.', 'danger')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/make_admin')
@login_required
def make_admin(user_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.get_or_404(user_id)
    user.role = Role.ADMIN
    db.session.commit()
    flash(f'{user.email} is now ADMIN', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/make_librarian')
@login_required
def make_librarian(user_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.get_or_404(user_id)
    user.role = Role.LIBRARIAN
    db.session.commit()
    flash(f'{user.email} is now LIBRARIAN', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/make_student')
@login_required
def make_student(user_id):
    if not admin_only():
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.get_or_404(user_id)
    user.role = Role.STUDENT
    db.session.commit()
    flash(f'{user.email} is now STUDENT', 'secondary')
    return redirect(url_for('admin.dashboard'))