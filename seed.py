# seed.py
from app import app, db
from models import Genre

genres = [
    "Science", "Technology", "Engineering", "Mathematics",
    "History", "Literature", "Arts", "Philosophy"
]

with app.app_context():
    for g in genres:
        # Only add if it doesn't already exist
        if not Genre.query.filter_by(name=g).first():
            db.session.add(Genre(name=g))
    db.session.commit()
    print("✅ Genres added successfully!")