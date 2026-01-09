"""
CyberShield Pro: Database Models
Defines all database tables and relationships.

Security Concepts Demonstrated:
- Password hashing with Werkzeug (PBKDF2)
- Role-based access control (RBAC)
- Activity logging for audit trails
- Secure file metadata storage
"""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class Role(db.Model):
    """
    Role model for RBAC (Role-Based Access Control).
    Separates user permissions into distinct roles.
    """
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    
    # Relationship
    users = db.relationship('User', backref='role', lazy='dynamic')
    
    def __repr__(self):
        return f'<Role {self.name}>'

class User(UserMixin, db.Model):
    """
    User model with authentication and authorization.
    
    Security Features:
    - Password hashing (never store plain text)
    - Email validation
    - Account status tracking
    - Role-based permissions
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150))
    
    # Role relationship
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    
    # Account metadata
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    activities = db.relationship('UserActivity', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    encrypted_files = db.relationship('EncryptedFile', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    threat_detections = db.relationship('ThreatDetection', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Hash password using Werkzeug's PBKDF2 implementation.
        PBKDF2 is a key derivation function that applies computational cost to make brute-force attacks harder.
        """
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Check if user has admin role."""
        return self.role and self.role.name == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

class UserActivity(db.Model):
    """
    Activity log for audit trail.
    Tracks all user actions for security monitoring and compliance.
    """
    __tablename__ = 'user_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)  # login, logout, file_upload, etc.
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(45))  # IPv6 compatible
    user_agent = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    severity = db.Column(db.String(20), default='info')  # info, warning, critical
    
    def __repr__(self):
        return f'<Activity {self.activity_type} by User {self.user_id}>'

class EncryptedFile(db.Model):
    """
    Metadata for encrypted files stored in secure vault.
    
    Security Design:
    - Stores only encrypted version on disk
    - Tracks encryption metadata for decryption
    - User-specific file isolation
    """
    __tablename__ = 'encrypted_files'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # File metadata
    original_filename = db.Column(db.String(255), nullable=False)
    encrypted_filename = db.Column(db.String(255), nullable=False, unique=True)
    file_size = db.Column(db.BigInteger)  # Original file size in bytes
    encrypted_size = db.Column(db.BigInteger)  # Encrypted file size
    file_type = db.Column(db.String(100))
    
    # Encryption metadata
    salt = db.Column(db.LargeBinary(32), nullable=False)  # For PBKDF2 key derivation
    nonce = db.Column(db.LargeBinary(16), nullable=False)  # For AES-GCM
    use_default_passphrase = db.Column(db.Boolean, default=False)  # True if encrypted without custom password
    
    # Timestamps
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_accessed = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<EncryptedFile {self.original_filename}>'

class ThreatDetection(db.Model):
    """
    Log of threats detected via VirusTotal scans.
    Provides historical record of security events.
    """
    __tablename__ = 'threat_detections'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # File information
    filename = db.Column(db.String(255), nullable=False)
    file_hash = db.Column(db.String(64), index=True)  # SHA-256 hash
    file_size = db.Column(db.BigInteger)
    
    # VirusTotal results
    detection_ratio = db.Column(db.String(50))  # e.g., "5/72"
    threat_level = db.Column(db.String(20))  # safe, suspicious, malicious
    scan_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Detailed results (JSON string)
    scan_results = db.Column(db.Text)  # Stores JSON of detection details
    
    # Action taken
    action_taken = db.Column(db.String(100))  # quarantined, deleted, allowed
    
    def __repr__(self):
        return f'<ThreatDetection {self.filename} - {self.threat_level}>'
