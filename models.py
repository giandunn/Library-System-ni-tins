from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class Role:
    ADMIN = 'ADMIN'
    LIBRARIAN = 'LIBRARIAN'
    STUDENT = 'STUDENT'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=Role.STUDENT)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_approved = db.Column(db.Boolean, default=False)   # admin must approve before login

    # Relationship: if user is deleted, their books are also deleted
    books = db.relationship(
        'Book',
        backref='creator',
        lazy=True,
        cascade="all, delete-orphan"
    )

class Genre(db.Model):
    __tablename__ = 'genres'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    # Relationship: if genre is deleted, its books are also deleted
    books = db.relationship(
        'Book',
        backref='genre',
        lazy=True,
        cascade="all, delete-orphan"
    )

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    author = db.Column(db.String(160), nullable=False)
    date_published = db.Column(db.Date, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    # Extra metadata
    rating_avg = db.Column(db.Float, default=0.0)
    rating_count = db.Column(db.Integer, default=0)
    views = db.Column(db.Integer, default=0)

    description = db.Column(db.Text)           # book summary/content
    image_url = db.Column(db.String(255))      # cover image
    file_url = db.Column(db.String(255))       # optional file (PDF, etc.)
    approved = db.Column(db.Boolean, default=False)

    # Foreign keys
    genre_id = db.Column(db.Integer, db.ForeignKey('genres.id'), nullable=False)
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)