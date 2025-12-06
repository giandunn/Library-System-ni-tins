from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Book, Role, Genre

student_bp = Blueprint('student', __name__, template_folder='templates')

def student_only():
    return current_user.is_authenticated and current_user.role == Role.STUDENT

# ---------------- STUDENT HOMEPAGE ---------------- #
@student_bp.route('/home')
@login_required
def homepage():
    if not student_only():
        flash('Student access required', 'danger')
        return redirect(url_for('auth.login'))

    # --- Filters ---
    search = request.args.get('search', '').strip()
    genre = request.args.get('genre', '')
    sort = request.args.get('sort', 'newest')

    # --- Base Query (only approved books) ---
    query = Book.query.filter_by(approved=True)

    # --- Search Filter ---
    if search:
        query = query.filter(
            (Book.title.ilike(f"%{search}%")) | (Book.author.ilike(f"%{search}%"))
        )

    # --- Genre Filter ---
    if genre.isdigit():
        query = query.filter(Book.genre_id == int(genre))

    # --- Sorting ---
    if sort == 'views':
        query = query.order_by(Book.views.desc())
    elif sort == 'rating':
        query = query.order_by(Book.rating_avg.desc())
    else:  # newest
        query = query.order_by(Book.date_created.desc())

    books = query.all()

    # --- Stats ---
    stats = {
        'book_count': Book.query.filter_by(approved=True).count(),
        'borrowed_count': 0  # placeholder until borrow feature is added
    }

    # --- Genres for dropdown ---
    genres = Genre.query.order_by(Genre.name.asc()).all()

    return render_template(
        'student/home_student.html',
        books=books,
        stats=stats,
        genres=genres,
        search=search,
        genre=genre,
        sort=sort
    )

# ---------------- STUDENT BOOK DETAIL ---------------- #
@student_bp.route('/books/<int:book_id>/detail', methods=['GET', 'POST'])
@login_required
def project_detail(book_id):
    if not student_only():
        flash('Student access required', 'danger')
        return redirect(url_for('auth.login'))

    book = Book.query.get_or_404(book_id)

    # ⭐ Handle rating submission
    if request.method == 'POST':
        rating = int(request.form.get('rating', 0))
        if rating >= 1 and rating <= 5:
            # update rating fields without rating_sum
            book.rating_count = (book.rating_count or 0) + 1

            # compute new average using weighted formula
            if book.rating_avg:
                total_score = book.rating_avg * (book.rating_count - 1)
            else:
                total_score = 0

            book.rating_avg = (total_score + rating) / book.rating_count

            db.session.commit()
            flash(f'Thank you for rating \"{book.title}\" ⭐ {rating}', 'success')
        else:
            flash('Invalid rating value.', 'danger')

        return redirect(url_for('student.project_detail', book_id=book.id))

    return render_template('student/project_detail.html', book=book)