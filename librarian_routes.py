from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Book, Role, Genre   # ✅ include Genre
from datetime import datetime
import os

librarian_bp = Blueprint('librarian', __name__, template_folder='templates')

def librarian_only():
    return current_user.is_authenticated and current_user.role == Role.LIBRARIAN

# ---------------- DASHBOARD ---------------- #
@librarian_bp.route('/dashboard')
@login_required
def dashboard():
    if not librarian_only():
        flash('Librarian access required', 'danger')
        return redirect(url_for('auth.login'))

    books = Book.query.order_by(Book.date_created.desc()).all()

    stats = {
        'book_count': len(books),
        'pending_count': sum(1 for b in books if not b.approved)
    }

    return render_template(
        'librarian/dashboard.html',
        books=books,
        stats=stats
    )

# ---------------- BOOK MANAGEMENT ---------------- #
@librarian_bp.route('/books/add', methods=['GET', 'POST'])
@login_required
def add_book():
    if not librarian_only():
        flash('Librarian access required', 'danger')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        title = request.form['title'].strip()
        author = request.form['author'].strip()

        # ✅ Convert date string → Python date object
        date_published_str = request.form['date_published'].strip()
        date_published = None
        if date_published_str:
            try:
                date_published = datetime.strptime(date_published_str, "%Y-%m-%d").date()
            except ValueError:
                flash('Invalid date format. Please use YYYY-MM-DD.', 'danger')
                return redirect(url_for('librarian.add_book'))

        description = request.form['description'].strip() or None

        # ✅ Handle file upload
        image_file = request.files.get('image_file')
        image_url = None
        if image_file and image_file.filename != '':
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)  # ensure folder exists
            upload_path = os.path.join(upload_folder, image_file.filename)
            image_file.save(upload_path)
            # ✅ Store only relative path in DB
            image_url = f"uploads/{image_file.filename}"

        # ✅ Assign genre_id directly
        genre_choice = request.form.get('genre')
        genre_id = int(genre_choice) if genre_choice else None

        book = Book(
            title=title,
            author=author,
            date_published=date_published,
            image_url=image_url,
            description=description,
            creator_id=current_user.id,
            approved=False,  # always false until admin approves
            genre_id=genre_id
        )
        db.session.add(book)
        db.session.commit()
        flash('Book added successfully!', 'success')
        return redirect(url_for('librarian.dashboard'))

    # ✅ Pass genres to template
    genres = Genre.query.order_by(Genre.name.asc()).all()
    return render_template('librarian/add_book.html', genres=genres)


@librarian_bp.route('/books/<int:book_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_book(book_id):
    if not librarian_only():
        flash('Librarian access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)

    if request.method == 'POST':
        book.title = request.form['title'].strip()
        book.author = request.form['author'].strip()

        # ✅ Convert date string → Python date object
        date_published_str = request.form['date_published'].strip()
        if date_published_str:
            try:
                book.date_published = datetime.strptime(date_published_str, "%Y-%m-%d").date()
            except ValueError:
                flash('Invalid date format. Please use YYYY-MM-DD.', 'danger')
                return redirect(url_for('librarian.edit_book', book_id=book.id))

        book.description = request.form['description'].strip() or None

        # ✅ Handle file upload (optional update)
        image_file = request.files.get('image_file')
        if image_file and image_file.filename != '':
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            upload_path = os.path.join(upload_folder, image_file.filename)
            image_file.save(upload_path)
            # ✅ Store only relative path in DB
            book.image_url = f"uploads/{image_file.filename}"

        # ✅ Assign genre_id directly
        genre_choice = request.form.get('genre')
        book.genre_id = int(genre_choice) if genre_choice else None

        db.session.commit()
        flash('Book updated successfully!', 'info')
        return redirect(url_for('librarian.dashboard'))

    # ✅ Pass genres to template
    genres = Genre.query.order_by(Genre.name.asc()).all()
    return render_template('librarian/edit_book.html', book=book, genres=genres)


@librarian_bp.route('/books/<int:book_id>/delete')
@login_required
def delete_book(book_id):
    if not librarian_only():
        flash('Librarian access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash('Book deleted successfully!', 'danger')
    return redirect(url_for('librarian.dashboard'))

# ---------------- DETAILS ROUTE ---------------- #
@librarian_bp.route('/books/<int:book_id>/details')
@login_required
def book_details(book_id):
    if not librarian_only():
        flash('Librarian access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)
    genres = Genre.query.order_by(Genre.name.asc()).all()

    return render_template(
        'librarian/book_details.html',
        book=book,
        genres=genres
    )