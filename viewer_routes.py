from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Book, Role

viewer_bp = Blueprint('viewer', __name__, template_folder='templates')

def viewer_only():
    return current_user.is_authenticated and current_user.role == Role.STUDENT  # or VIEWER if added

@viewer_bp.route('/dashboard')
@login_required
def dashboard():
    if not viewer_only():
        return render_template('home.html')

    books = Book.query.filter_by(approved=True).all()
    most_viewed = Book.query.filter_by(approved=True).order_by(Book.views.desc()).first()
    highest_rated = Book.query.filter_by(approved=True).order_by(Book.rating_avg.desc()).first()

    stats = {
        'total_books': len(books),
        'most_viewed': most_viewed,
        'highest_rated': highest_rated
    }

    return render_template('viewer/dashboard.html', stats=stats)