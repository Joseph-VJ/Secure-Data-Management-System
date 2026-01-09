"""
Filesystem utilities for managing uploads and secure storage.
"""
import os

def get_app_root():
    """Get the root directory of the application."""
    # Assumes this file is in app/utils/filesystem.py
    # app/utils/filesystem.py -> app/utils -> app -> root
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_upload_dir():
    """Get the base upload directory."""
    return os.path.join(get_app_root(), 'uploads')

def get_encrypted_file_dir(user_id):
    """
    Get the directory for a user's encrypted files.
    Creates the directory if it doesn't exist.
    """
    path = os.path.join(get_upload_dir(), 'encrypted', str(user_id))
    os.makedirs(path, exist_ok=True)
    return path

def get_temp_file_dir():
    """
    Get the directory for temporary file uploads.
    Creates the directory if it doesn't exist.
    """
    path = os.path.join(get_upload_dir(), 'original')
    os.makedirs(path, exist_ok=True)
    return path

def get_encrypted_file_path(user_id, filename):
    """Get the full path for a user's encrypted file."""
    return os.path.join(get_encrypted_file_dir(user_id), filename)

def get_temp_file_path(filename, user_id=None):
    """
    Get the full path for a temporary file.
    Optionally prefixes with user_id for isolation.
    """
    if user_id:
        filename = f"{user_id}_{filename}"
    return os.path.join(get_temp_file_dir(), filename)

def get_backup_path(filename):
    """Get the path for a system backup file."""
    return os.path.join(get_upload_dir(), filename)
