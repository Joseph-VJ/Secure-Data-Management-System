"""
CyberShield Pro: Advanced Web Security Demo
Entry Point - Application Launcher

This script initializes and runs the Flask application.
For educational purposes demonstrating:
- Proper Flask application factory pattern
- Environment variable configuration
- Database initialization with seed data
"""

import os
from app import create_app, db
from app.models import User, Role

# Create Flask application instance
app = create_app()

def init_database():
    """
    Initialize database with tables and seed data.
    Creates admin user and sample data for demonstration.
    """
    with app.app_context():
        # Create all database tables
        db.create_all()
        
        # Check if admin role exists
        admin_role = Role.query.filter_by(name='admin').first()
        if not admin_role:
            admin_role = Role(name='admin', description='Administrator with full access')
            db.session.add(admin_role)
        
        user_role = Role.query.filter_by(name='user').first()
        if not user_role:
            user_role = Role(name='user', description='Regular user with limited access')
            db.session.add(user_role)
        
        # Check if admin user exists
        admin_user = User.query.filter_by(email='admin@cybershield.local').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@cybershield.local',
                full_name='System Administrator'
            )
            admin_user.set_password('Admin@123')  # Strong default password
            admin_user.role = admin_role
            db.session.add(admin_user)
            print("✓ Created admin user: admin@cybershield.local / Admin@123")
        
        # Create sample regular user
        sample_user = User.query.filter_by(email='user@cybershield.local').first()
        if not sample_user:
            sample_user = User(
                username='demouser',
                email='user@cybershield.local',
                full_name='Demo User'
            )
            sample_user.set_password('User@123')
            sample_user.role = user_role
            db.session.add(sample_user)
            print("✓ Created demo user: user@cybershield.local / User@123")
        
        db.session.commit()
        print("✓ Database initialized successfully")

def create_directories():
    """
    Create necessary directories for file uploads and logs.
    Demonstrates proper file system organization for security.
    """
    directories = [
        'uploads',
        'uploads/original',
        'uploads/encrypted',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✓ Created required directories")

if __name__ == '__main__':
    # Create necessary directories
    create_directories()
    
    # Initialize database with seed data
    init_database()
    
    # Run the application
    print("\n" + "="*60)
    print("🛡️  CyberShield Pro - Advanced Web Security Demo")
    print("="*60)
    print("Server running at: http://localhost:5000")
    print("Admin Login: admin@cybershield.local / Admin@123")
    print("User Login: user@cybershield.local / User@123")
    print("="*60 + "\n")
    
    # Run Flask development server
    # In production, use a proper WSGI server like Gunicorn
    app.run(debug=True, host='0.0.0.0', port=5000)
