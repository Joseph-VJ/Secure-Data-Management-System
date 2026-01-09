import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """
    Application Configuration
    Separates configuration from application logic.
    """
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File Upload Configuration (300MB limit)
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 314572800))
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')

    # VirusTotal API Configuration
    VT_API_KEY = os.getenv('VT_API_KEY', '')
