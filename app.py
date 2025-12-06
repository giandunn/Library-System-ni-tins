from flask import Flask, render_template
from flask_migrate import Migrate
from models import db
from auth import auth_bp, login_manager
from admin_routes import admin_bp
from librarian_routes import librarian_bp
from student_routes import student_bp
from viewer_routes import viewer_bp

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'change-this-in-production'

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)
migrate = Migrate(app, db)   # NEW: enable Flask-Migrate

# Blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(librarian_bp, url_prefix='/librarian')
app.register_blueprint(student_bp, url_prefix='/student')
app.register_blueprint(viewer_bp, url_prefix='/viewer')

@app.route('/')
def home():
    return render_template('home.html')

if __name__ == '__main__':
    # ❌ Remove db.create_all() — migrations handle schema changes now
    app.run(debug=True)