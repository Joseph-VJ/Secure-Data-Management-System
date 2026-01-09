"""Test script to verify database and users"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models import User, Role

app = create_app()

with app.app_context():
    print("\n=== DATABASE CHECK ===\n")
    
    # Check roles
    roles = Role.query.all()
    print(f"Roles in database: {len(roles)}")
    for role in roles:
        print(f"  - {role.name}")
    
    # Check users
    users = User.query.all()
    print(f"\nUsers in database: {len(users)}")
    for user in users:
        print(f"\n  User: {user.username}")
        print(f"    Email: {user.email}")
        print(f"    Full Name: {user.full_name}")
        print(f"    Role: {user.role.name if user.role else 'No role'}")
        print(f"    Active: {user.is_active}")
        print(f"    Password Hash: {user.password_hash[:50]}...")
        
        # Test password
        print(f"    Testing password 'Admin@123': {user.check_password('Admin@123')}")
        print(f"    Testing password 'User@123': {user.check_password('User@123')}")
    
    print("\n=== Testing Login ===\n")
    
    # Test admin login
    admin = User.query.filter_by(email='admin@cybershield.local').first()
    if admin:
        print(f"Admin user found: {admin.username}")
        print(f"Password check (Admin@123): {admin.check_password('Admin@123')}")
        print(f"Is admin: {admin.is_admin()}")
    else:
        print("Admin user NOT FOUND!")
    
    # Test regular user login
    user = User.query.filter_by(email='user@cybershield.local').first()
    if user:
        print(f"\nRegular user found: {user.username}")
        print(f"Password check (User@123): {user.check_password('User@123')}")
        print(f"Is admin: {user.is_admin()}")
    else:
        print("Regular user NOT FOUND!")
