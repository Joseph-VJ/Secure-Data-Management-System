# 🚀 Quick Start Guide - CyberShield Pro

## Immediate Setup (5 Minutes)

### 1. Get VirusTotal API Key (2 minutes)

1. Visit: https://www.virustotal.com/
2. Click "Sign Up" (top-right)
3. Verify your email
4. Go to: https://www.virustotal.com/gui/my-apikey
5. Copy your API key

### 2. Configure Application (1 minute)

Open the `.env` file and replace the placeholder:

```env
VT_API_KEY=your_virustotal_api_key_here
```

With your actual API key:

```env
VT_API_KEY=abc123def456...your_actual_key
```

Save the file.

### 3. Install Dependencies (2 minutes)

Open PowerShell in the project directory and run:

```powershell
# Create virtual environment (if not already created)
python -m venv venv

# Activate it
.\venv\Scripts\Activate

# Install all dependencies
pip install -r requirements.txt
```

### 4. Run the Application (30 seconds)

```powershell
python run.py
```

You'll see:

```
✓ Created required directories
✓ Created admin user: admin@cybershield.local / Admin@123
✓ Created demo user: user@cybershield.local / User@123
✓ Database initialized successfully

============================================================
🛡️  CyberShield Pro - Advanced Web Security Demo
============================================================
Server running at: http://localhost:5000
Admin Login: admin@cybershield.local / Admin@123
User Login: user@cybershield.local / User@123
============================================================
```

### 5. Open Browser

Navigate to: **http://localhost:5000**

## Default Login Credentials

**Admin Account:**
- Email: `admin@cybershield.local`
- Password: `Admin@123`

**User Account:**
- Email: `user@cybershield.local`
- Password: `User@123`

## First Actions to Try

### 1. Test File Scanner (VirusTotal)

1. Login with any account
2. Click **File Scanner** in navigation
3. Download EICAR test file: https://www.eicar.org/download-anti-malware-testfile/
4. Upload the EICAR file
5. Wait ~20 seconds for scan
6. See detection results from 70+ antivirus engines!

### 2. Test File Encryption

1. Click **Secure Vault**
2. Upload any file (PDF, image, document)
3. Enter passphrase: `TestPassword123!`
4. Confirm passphrase
5. Click **Encrypt & Upload**
6. To decrypt: Click decrypt, enter passphrase, download

### 3. Test Vulnerability Demo

1. Click **Demo** in navigation
2. In vulnerable input, type: `<script>alert('XSS')</script>`
3. See it execute in output (simulated)
4. In secure input, type same payload
5. See real-time warning and sanitization!

### 4. View Admin Dashboard (Admin Only)

1. Login as admin
2. Click **Admin** → **Admin Dashboard**
3. View system statistics
4. Click **Manage Users** to see user management
5. Click **Backup System** to export database

## Common Issues

### "VirusTotal API key not configured"
- Check `.env` file exists
- Verify API key is correct (no quotes needed)
- Restart Flask application

### "Module not found"
- Activate virtual environment: `.\venv\Scripts\Activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### "Port 5000 already in use"
- Close other Flask applications
- Or run on different port: `flask run --port 5001`

## Project Features Summary

✅ **User Authentication** - Secure login with strong password policy  
✅ **File Scanner** - VirusTotal integration (up to 300MB files)  
✅ **File Encryption** - AES-256-GCM with chunked processing  
✅ **Real-time Validation** - Instant attack pattern detection  
✅ **Threat Logging** - Complete history of scans and detections  
✅ **Activity Monitoring** - Full audit trail of user actions  
✅ **Admin Dashboard** - System-wide management and statistics  
✅ **Vulnerability Demos** - Interactive security education  
✅ **Responsive UI** - Modern dark theme, mobile-friendly  

## Technologies Used

- **Backend:** Python 3.8+, Flask 3.0, SQLAlchemy
- **Security:** Werkzeug (hashing), cryptography (AES), bleach (sanitization)
- **API:** VirusTotal v3 (70+ antivirus engines)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Database:** SQLite (easily switchable to PostgreSQL/MySQL)

## File Structure

```
CyberShield-Pro/
├── app/                  # Application code
│   ├── __init__.py      # Flask factory
│   ├── models.py        # Database models
│   ├── forms.py         # Form definitions
│   ├── routes.py        # URL routes
│   └── utils.py         # Encryption, VirusTotal, validation
├── static/              # CSS, JavaScript
├── templates/           # HTML templates
├── uploads/             # File storage (auto-created)
├── logs/                # Application logs (auto-created)
├── run.py               # Entry point
├── requirements.txt     # Dependencies
├── .env                 # Configuration (your API key here!)
└── README.md            # Full documentation
```

## Next Steps

1. **Read Full Documentation:** See `README.md` for complete feature list
2. **Explore Code:** Check inline comments explaining security concepts
3. **Customize:** Modify for your specific project needs
4. **Extend:** Add new features (2FA, more attack demos, etc.)
5. **Present:** Use for college project demonstration

## Support

For detailed documentation, troubleshooting, and educational content, see:
- **README.md** - Complete project documentation
- **Code Comments** - Detailed explanations in source files
- **Vulnerabilities Demo** - Interactive learning page in app

## Remember

⚠️ This is an **educational project** demonstrating security concepts.  
⚠️ Change default passwords before any public deployment.  
⚠️ VirusTotal free tier has rate limits (4/min, 500/day).  

---

**Happy Coding! 🛡️**

Questions? Review the full README.md or check code comments for detailed explanations.
