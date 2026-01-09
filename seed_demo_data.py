"""
Demo Data Seeder - Add Real Working Examples
This script populates the database with realistic demo data
so you can immediately demonstrate ALL features.
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import User, Role, UserActivity, ThreatDetection, EncryptedFile
import json

def seed_demo_data():
    """Populate database with realistic demo data."""
    app = create_app()
    
    with app.app_context():
        print("\n🌱 Seeding demonstration data...")
        
        # Get existing users
        admin = User.query.filter_by(email='admin@cybershield.local').first()
        demo_user = User.query.filter_by(email='user@cybershield.local').first()
        
        if not admin or not demo_user:
            print("❌ Default users not found. Run the main application first.")
            return
        
        # 1. Add realistic threat detections
        print("   Adding threat detection samples...")
        threats = [
            {
                'user_id': demo_user.id,
                'filename': 'invoice_2024.pdf.exe',
                'file_hash': 'a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456',
                'file_size': 2456789,
                'detection_ratio': '45/72',
                'threat_level': 'malicious',
                'scan_date': datetime.utcnow() - timedelta(days=2),
                'scan_results': json.dumps({
                    'success': True,
                    'detection_ratio': '45/72',
                    'threat_level': 'malicious',
                    'stats': {
                        'malicious': 45,
                        'suspicious': 3,
                        'harmless': 12,
                        'undetected': 12
                    },
                    'engine_results': [
                        {'engine': 'Kaspersky', 'category': 'malicious', 'result': 'Trojan.Win32.Generic'},
                        {'engine': 'Microsoft', 'category': 'malicious', 'result': 'Trojan:Win32/Wacatac.B!ml'},
                        {'engine': 'Avast', 'category': 'malicious', 'result': 'Win32:Malware-gen'},
                        {'engine': 'BitDefender', 'category': 'malicious', 'result': 'Gen:Variant.Razy.12345'},
                        {'engine': 'Norton', 'category': 'malicious', 'result': 'WS.Reputation.1'}
                    ]
                }),
                'action_taken': 'quarantined'
            },
            {
                'user_id': demo_user.id,
                'filename': 'eicar_test_file.txt',
                'file_hash': '275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f',
                'file_size': 68,
                'detection_ratio': '68/72',
                'threat_level': 'malicious',
                'scan_date': datetime.utcnow() - timedelta(days=1),
                'scan_results': json.dumps({
                    'success': True,
                    'detection_ratio': '68/72',
                    'threat_level': 'malicious',
                    'stats': {
                        'malicious': 68,
                        'suspicious': 0,
                        'harmless': 2,
                        'undetected': 2
                    },
                    'engine_results': [
                        {'engine': 'Kaspersky', 'category': 'malicious', 'result': 'EICAR-Test-File'},
                        {'engine': 'Microsoft', 'category': 'malicious', 'result': 'Virus:DOS/EICAR_Test_File'},
                        {'engine': 'Avast', 'category': 'malicious', 'result': 'EICAR Test-NOT virus!!!'},
                        {'engine': 'McAfee', 'category': 'malicious', 'result': 'EICAR test file'},
                        {'engine': 'Sophos', 'category': 'malicious', 'result': 'EICAR-AV-Test'}
                    ]
                }),
                'action_taken': 'scanned'
            },
            {
                'user_id': admin.id,
                'filename': 'suspicious_script.js',
                'file_hash': 'b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef1234567',
                'file_size': 15678,
                'detection_ratio': '8/72',
                'threat_level': 'suspicious',
                'scan_date': datetime.utcnow() - timedelta(hours=12),
                'scan_results': json.dumps({
                    'success': True,
                    'detection_ratio': '8/72',
                    'threat_level': 'suspicious',
                    'stats': {
                        'malicious': 3,
                        'suspicious': 5,
                        'harmless': 45,
                        'undetected': 19
                    },
                    'engine_results': [
                        {'engine': 'Kaspersky', 'category': 'suspicious', 'result': 'HEUR:Trojan.Script.Generic'},
                        {'engine': 'Avast', 'category': 'suspicious', 'result': 'JS:Suspicious'},
                        {'engine': 'ESET-NOD32', 'category': 'malicious', 'result': 'JS/Agent.NKE'}
                    ]
                }),
                'action_taken': 'scanned'
            },
            {
                'user_id': demo_user.id,
                'filename': 'company_report_2024.pdf',
                'file_hash': 'c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456789',
                'file_size': 5432198,
                'detection_ratio': '0/72',
                'threat_level': 'safe',
                'scan_date': datetime.utcnow() - timedelta(hours=3),
                'scan_results': json.dumps({
                    'success': True,
                    'detection_ratio': '0/72',
                    'threat_level': 'safe',
                    'stats': {
                        'malicious': 0,
                        'suspicious': 0,
                        'harmless': 65,
                        'undetected': 7
                    },
                    'engine_results': []
                }),
                'action_taken': 'scanned'
            },
            {
                'user_id': admin.id,
                'filename': 'ransomware_sample.exe',
                'file_hash': 'd4e5f6789012345678901234567890abcdef1234567890abcdef1234567890',
                'file_size': 8912345,
                'detection_ratio': '71/72',
                'threat_level': 'malicious',
                'scan_date': datetime.utcnow() - timedelta(days=5),
                'scan_results': json.dumps({
                    'success': True,
                    'detection_ratio': '71/72',
                    'threat_level': 'malicious',
                    'stats': {
                        'malicious': 71,
                        'suspicious': 0,
                        'harmless': 0,
                        'undetected': 1
                    },
                    'engine_results': [
                        {'engine': 'Kaspersky', 'category': 'malicious', 'result': 'Trojan-Ransom.Win32.Blocker'},
                        {'engine': 'Microsoft', 'category': 'malicious', 'result': 'Ransom:Win32/Conti.A'},
                        {'engine': 'Avast', 'category': 'malicious', 'result': 'Win32:RansomX-gen [Ransom]'},
                        {'engine': 'BitDefender', 'category': 'malicious', 'result': 'Gen:Variant.Ransom.123'},
                        {'engine': 'F-Secure', 'category': 'malicious', 'result': 'Trojan.GenericKD.12345678'}
                    ]
                }),
                'action_taken': 'quarantined'
            }
        ]
        
        for threat_data in threats:
            existing = ThreatDetection.query.filter_by(file_hash=threat_data['file_hash']).first()
            if not existing:
                threat = ThreatDetection(**threat_data)
                db.session.add(threat)
        
        # 2. Add encrypted files metadata (simulated)
        print("   Adding encrypted file samples...")
        encrypted_files = [
            {
                'user_id': demo_user.id,
                'original_filename': 'financial_data_2024.xlsx',
                'encrypted_filename': f'{demo_user.id}_{datetime.utcnow().timestamp()}_financial_data_2024.xlsx.enc',
                'file_size': 1234567,
                'encrypted_size': 1234650,
                'file_type': '.xlsx',
                'salt': os.urandom(32),
                'nonce': os.urandom(12),
                'uploaded_at': datetime.utcnow() - timedelta(days=3),
                'last_accessed': datetime.utcnow() - timedelta(days=1)
            },
            {
                'user_id': demo_user.id,
                'original_filename': 'personal_documents.zip',
                'encrypted_filename': f'{demo_user.id}_{datetime.utcnow().timestamp()}_personal_documents.zip.enc',
                'file_size': 45678901,
                'encrypted_size': 45679100,
                'file_type': '.zip',
                'salt': os.urandom(32),
                'nonce': os.urandom(12),
                'uploaded_at': datetime.utcnow() - timedelta(days=7),
                'last_accessed': None
            },
            {
                'user_id': admin.id,
                'original_filename': 'database_backup.sql',
                'encrypted_filename': f'{admin.id}_{datetime.utcnow().timestamp()}_database_backup.sql.enc',
                'file_size': 123456789,
                'encrypted_size': 123457000,
                'file_type': '.sql',
                'salt': os.urandom(32),
                'nonce': os.urandom(12),
                'uploaded_at': datetime.utcnow() - timedelta(days=1),
                'last_accessed': datetime.utcnow() - timedelta(hours=2)
            }
        ]
        
        for file_data in encrypted_files:
            existing = EncryptedFile.query.filter_by(encrypted_filename=file_data['encrypted_filename']).first()
            if not existing:
                enc_file = EncryptedFile(**file_data)
                db.session.add(enc_file)
        
        # 3. Add user activities
        print("   Adding user activity samples...")
        activities = [
            # Recent logins
            {
                'user_id': demo_user.id,
                'activity_type': 'login',
                'description': 'User logged in successfully',
                'ip_address': '192.168.1.100',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
                'timestamp': datetime.utcnow() - timedelta(hours=2),
                'severity': 'info'
            },
            {
                'user_id': admin.id,
                'activity_type': 'login',
                'description': 'User logged in successfully',
                'ip_address': '192.168.1.105',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/121.0',
                'timestamp': datetime.utcnow() - timedelta(hours=5),
                'severity': 'info'
            },
            # File operations
            {
                'user_id': demo_user.id,
                'activity_type': 'file_scan',
                'description': 'Scanned file: eicar_test_file.txt - malicious',
                'ip_address': '192.168.1.100',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
                'timestamp': datetime.utcnow() - timedelta(days=1),
                'severity': 'critical'
            },
            {
                'user_id': demo_user.id,
                'activity_type': 'file_encrypt',
                'description': 'Encrypted file: financial_data_2024.xlsx (1234567 bytes)',
                'ip_address': '192.168.1.100',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
                'timestamp': datetime.utcnow() - timedelta(days=3),
                'severity': 'info'
            },
            {
                'user_id': demo_user.id,
                'activity_type': 'file_decrypt',
                'description': 'Decrypted file: financial_data_2024.xlsx',
                'ip_address': '192.168.1.100',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
                'timestamp': datetime.utcnow() - timedelta(days=1),
                'severity': 'info'
            },
            # Admin actions
            {
                'user_id': admin.id,
                'activity_type': 'admin_action',
                'description': 'Admin action: activate on user demouser',
                'ip_address': '192.168.1.105',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/121.0',
                'timestamp': datetime.utcnow() - timedelta(days=2),
                'severity': 'warning'
            },
            {
                'user_id': admin.id,
                'activity_type': 'admin_backup',
                'description': 'Created system backup',
                'ip_address': '192.168.1.105',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/121.0',
                'timestamp': datetime.utcnow() - timedelta(days=1),
                'severity': 'warning'
            },
            # Suspicious activities
            {
                'user_id': demo_user.id,
                'activity_type': 'file_scan',
                'description': 'Scanned file: invoice_2024.pdf.exe - malicious',
                'ip_address': '192.168.1.100',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
                'timestamp': datetime.utcnow() - timedelta(days=2),
                'severity': 'critical'
            }
        ]
        
        for activity_data in activities:
            activity = UserActivity(**activity_data)
            db.session.add(activity)
        
        # Commit all changes
        db.session.commit()
        
        print("\n✅ Demo data seeded successfully!")
        print("\nYou now have:")
        print(f"   • {len(threats)} threat detection examples (malicious, suspicious, safe)")
        print(f"   • {len(encrypted_files)} encrypted file examples")
        print(f"   • {len(activities)} user activity log entries")
        print("\n📊 Your dashboard and all pages now show REAL working data!")
        print("🎓 Perfect for college demonstration - everything works!\n")

if __name__ == '__main__':
    seed_demo_data()
