from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = "lab6-flask-courses-secret-key"
SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'lab6_courses.db'}"
SQLALCHEMY_TRACK_MODIFICATIONS = False
