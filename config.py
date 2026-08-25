import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'citizenfix-secret-key-fallback-2026')
    
    # SQLite default, easily swapped to MySQL/PostgreSQL via DATABASE_URL env var
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'citizenfix.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', 'YOUR_GOOGLE_MAPS_API_KEY')
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max image upload limit
    
    CATEGORIES = [
        'Pothole',
        'Garbage',
        'Water Leak',
        'Broken Streetlight',
        'Stray Animal',
        'Other'
    ]
