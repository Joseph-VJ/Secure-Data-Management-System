# 🛡️ CyberShield Pro: Advanced Web Security Demo

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Security](https://img.shields.io/badge/Security-Educational-red.svg)

A comprehensive, educational web application demonstrating real-world cybersecurity practices, including large file handling, API integration, encryption, threat detection, and attack prevention techniques. Built for college-level cyber security projects.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Features Documentation](#features-documentation)
- [Security Implementations](#security-implementations)
- [Educational Value](#educational-value)
- [API Rate Limits](#api-rate-limits)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

**CyberShield Pro** is a full-stack web security demonstration platform that showcases enterprise-level security practices in an educational context. The application implements:

- **Real-time threat detection** using VirusTotal API (70+ antivirus engines)
- **Military-grade encryption** (AES-256-GCM) with chunked processing for large files (up to 300MB)
- **Role-based access control** (RBAC) with admin and user roles
- **Real-time input validation** to prevent XSS, SQL injection, and other attacks
- **Comprehensive audit logging** for security monitoring
- **Interactive vulnerability demonstrations** for learning

### Learning Outcomes

Students will learn:
1. How to implement secure authentication and authorization
2. File encryption/decryption with proper key management
3. Integration with third-party security APIs (VirusTotal)
4. Handling large file uploads securely and efficiently
5. Input validation and sanitization techniques
6. CSRF protection and security headers
7. Audit logging and activity monitoring
8. Common web vulnerabilities and their mitigations

---

## ✨ Key Features

### 1. **User Authentication & Authorization**
- Secure registration with strong password policy enforcement
- Email-based authentication with bcrypt password hashing (PBKDF2)
- Role-based access control (Admin/User)
- Session management with Flask-Login
- Account activation/deactivation capabilities

### 2. **Threat Detection Module** (VirusTotal Integration)
- Upload files up to **300MB** for malware scanning
- Automatic handling of small (<32MB) and large (>32MB) files
- Integration with VirusTotal API v3 (70+ antivirus engines)
- Detailed scan reports with detection ratios and engine results
- Real-time upload progress indicators
- Historical threat logging and analytics

### 3. **Secure File Vault** (AES-256 Encryption)
- **Chunked encryption/decryption** for memory-efficient large file processing
- AES-GCM authenticated encryption with 256-bit keys
- PBKDF2 key derivation (100,000 iterations) from user passphrases
- Optional pre-encryption VirusTotal scanning
- User-specific file isolation and management
- Secure file deletion

### 4. **Input Validation & Attack Prevention**
- **Real-time AJAX validation** with instant feedback
- Detection of XSS, SQL injection, path traversal, and command injection patterns
- Server-side sanitization using bleach library
- CSRF protection on all forms (Flask-WTF)
- Security headers (X-Frame-Options, CSP, etc.)

### 5. **Monitoring & Auditing**
- Comprehensive activity logging (login, file operations, admin actions)
- IP address and user agent tracking
- Severity-based log classification
- Filterable audit trails
- Real-time activity feeds

### 6. **Admin Dashboard**
- System-wide statistics and analytics
- User management (activate/deactivate, role assignment, deletion)
- Threat overview across all users
- Complete activity audit trail
- Database backup/export functionality

### 7. **Vulnerabilities Demo**
- Interactive side-by-side comparison of vulnerable vs. secure code
- Live demonstrations of XSS, SQL injection, CSRF
- Educational explanations of attack vectors and mitigations
- Real-time validation testing playground

### 8. **Responsive UI**
- Modern cybersecurity-themed dark mode design
- Mobile-responsive layout (Flexbox/Grid)
- Font Awesome icons
- Progress bars and loading indicators
- Flash messages and notifications

---

## 🛠 Technology Stack

### Backend
- **Python 3.8+**
- **Flask 3.0** - Web framework
- **Flask-SQLAlchemy** - ORM for database operations
- **Flask-Login** - Session management
- **Flask-WTF** - Forms and CSRF protection
- **SQLite** - Database (easily switchable to PostgreSQL/MySQL)

### Security Libraries
- **Werkzeug** - Password hashing (PBKDF2)
- **cryptography** - AES-GCM encryption
- **bleach** - HTML sanitization
- **requests** - VirusTotal API integration

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern styling (Flexbox, Grid, animations)
- **Vanilla JavaScript** - Interactivity and AJAX
- **Font Awesome** - Icons
- **Google Fonts** - Typography (Inter)

### Configuration
- **python-dotenv** - Environment variable management

---

## 📁 Project Structure

```
CyberShield-Pro/
│
├── app/
│   ├── __init__.py          # Flask app factory, configuration
│   ├── models.py            # Database models (User, Role, Activity, etc.)
│   ├── forms.py             # WTForms definitions with validation
│   ├── routes.py            # All application routes and views
│   └── utils.py             # Utilities (encryption, VirusTotal, validation)
│
├── static/
│   ├── css/
│   │   └── style.css        # Main stylesheet (responsive, dark theme)
│   └── js/
│       └── main.js          # JavaScript for interactivity
│
├── templates/               # Jinja2 templates
│   ├── base.html           # Base template with navigation
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   ├── dashboard.html      # User dashboard
│   ├── admin_dashboard.html # Admin dashboard
│   ├── file_scanner.html   # VirusTotal file scanner
│   ├── secure_vault.html   # File encryption vault
│   ├── threat_log.html     # Threat detection history
│   ├── user_activity.html  # Activity audit log
│   ├── vulnerabilities_demo.html # Security demo page
│   └── admin_users.html    # User management page
│
├── uploads/                # File storage (auto-created)
│   ├── original/           # Temporary storage for uploads
│   └── encrypted/          # Encrypted files by user_id
│
├── logs/                   # Application logs (auto-created)
│   └── app.log
│
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── database.db            # SQLite database (auto-created)
└── README.md              # This file
```

---

## 🚀 Installation & Setup

### Prerequisites

- **Python 3.8 or higher**
- **pip** (Python package manager)
- **VirusTotal API key** (free from [virustotal.com](https://www.virustotal.com/gui/my-apikey))

### Step 1: Clone or Download the Project

```bash
cd "f:\college-project\Secure Data Management System-test"
```

### Step 2: Create Virtual Environment (Recommended)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Flask and extensions (SQLAlchemy, Login, WTF)
- cryptography (for AES encryption)
- bleach (for sanitization)
- requests (for VirusTotal API)
- python-dotenv (for environment config)
- email-validator (for form validation)

### Step 4: Get VirusTotal API Key

1. Visit [VirusTotal](https://www.virustotal.com/)
2. Sign up for a free account
3. Navigate to [API Key](https://www.virustotal.com/gui/my-apikey)
4. Copy your API key

**Free Tier Limits:**
- 4 requests per minute
- 500 requests per day
- Sufficient for demonstration and learning!

---

## ⚙️ Configuration

### Step 1: Create Environment File

Copy the example environment file:

```bash
cp .env.example .env
```

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

### Step 2: Edit `.env` File

Open `.env` and configure:

```env
# VirusTotal API Configuration
VT_API_KEY=your_actual_api_key_here

# Flask Configuration
SECRET_KEY=your_random_secret_key_here
FLASK_ENV=development

# Database
DATABASE_URI=sqlite:///database.db

# Upload Configuration
MAX_CONTENT_LENGTH=314572800  # 300MB in bytes
UPLOAD_FOLDER=uploads
```

**Important:**
- Replace `your_actual_api_key_here` with your VirusTotal API key
- Generate a strong `SECRET_KEY` (use `python -c "import secrets; print(secrets.token_hex(32))"`)
- Never commit `.env` to version control!

### Step 3: Initialize Database

The database is automatically created on first run, but you can manually initialize:

```bash
python run.py
```

This will:
- Create `database.db` SQLite file
- Create all tables
- Seed admin and demo user accounts
- Create necessary directories (`uploads/`, `logs/`)

---

## ▶️ Running the Application

### Start the Server

```bash
python run.py
```

You should see:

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

### Access the Application

Open your browser and navigate to:

```
http://localhost:5000
```

### Default Credentials

**Administrator Account:**
- Email: `admin@cybershield.local`
- Password: `Admin@123`

**Regular User Account:**
- Email: `user@cybershield.local`
- Password: `User@123`

**⚠️ Change these passwords in production!**

---

## 📚 Features Documentation

### 1. File Scanner (VirusTotal Integration)

**How to Use:**
1. Navigate to **File Scanner** from the menu
2. Drag & drop or click to select a file (up to 300MB)
3. Click **Scan File**
4. Wait for analysis (may take 15-60 seconds)
5. View detailed results with threat level and engine detections

**Technical Details:**
- Files <32MB: Direct POST to VirusTotal `/files` endpoint
- Files >32MB: 
  1. GET upload URL from `/files/upload_url`
  2. PUT file to provided URL
  3. Poll for results
- Results show: Detection ratio, threat level (safe/suspicious/malicious), and individual engine verdicts

**Educational Points:**
- Demonstrates third-party API integration
- Shows handling of different file sizes
- Illustrates asynchronous processing patterns
- Rate limiting considerations

### 2. Secure Vault (File Encryption)

**How to Use:**
1. Navigate to **Secure Vault**
2. Select file to encrypt (up to 300MB)
3. Enter a strong passphrase (min 8 characters)
4. Optionally enable VirusTotal pre-scan
5. Click **Encrypt & Upload**
6. To decrypt: Click decrypt button, enter passphrase, download

**Technical Details:**
- **Algorithm:** AES-256-GCM (authenticated encryption)
- **Key Derivation:** PBKDF2-HMAC-SHA256 with 100,000 iterations
- **Chunked Processing:** 64KB chunks for memory efficiency
- **Metadata:** Salt and nonce stored in database, required for decryption
- **Storage:** Only encrypted version stored on disk

**Educational Points:**
- Proper encryption implementation for large files
- Key derivation vs direct key storage
- Importance of authentication tags (GCM)
- Memory-efficient streaming encryption

### 3. Real-Time Input Validation

**How to Use:**
1. Navigate to **Vulnerabilities Demo**
2. Type in the vulnerable vs secure input fields
3. Observe real-time detection of attack patterns

**Detected Patterns:**
- **XSS:** `<script>`, `javascript:`, `onerror=`, `onload=`
- **SQL Injection:** `UNION`, `SELECT`, `'OR 1=1`, `--`
- **Path Traversal:** `../`, `..\`
- **Command Injection:** `;`, `|`, `$()`, backticks

**Educational Points:**
- Client-side vs server-side validation
- Pattern matching for attack detection
- Sanitization vs validation
- Defense in depth

### 4. Admin Dashboard

**Features:**
- System-wide statistics (users, files, threats)
- User management (activate/deactivate, role changes, deletion)
- Complete activity audit across all users
- Backup database to JSON

**How to Access:**
- Login with admin credentials
- Admin menu appears in navigation
- Click **Admin Dashboard**

**User Management:**
1. Go to **Admin > Manage Users**
2. Select user and action
3. Confirm and execute

**Backup:**
- Click **Admin > Backup System**
- Downloads JSON file with database export
- Includes users, files metadata, threat logs, activities

### 5. Activity Logging & Monitoring

**Logged Events:**
- User authentication (login/logout)
- File operations (scan, encrypt, decrypt, delete)
- Admin actions (user management, backups)
- Failed login attempts

**Log Details:**
- Timestamp (UTC)
- User ID and username
- Activity type and description
- IP address
- User agent (browser/OS)
- Severity level (info/warning/critical)

**Viewing Logs:**
- **User Activity** page shows your logs
- **Admin** can view all user logs
- Color-coded by severity
- Searchable and filterable

---

## 🔒 Security Implementations

### 1. Authentication & Sessions

```python
# Password hashing with PBKDF2 (100,000+ iterations)
password_hash = generate_password_hash(password, method='pbkdf2:sha256')

# Session-based authentication with Flask-Login
# Secure session cookies (HTTPOnly, Secure in production)
```

### 2. CSRF Protection

```python
# All forms include CSRF tokens (Flask-WTF)
{{ form.hidden_tag() }}

# Server validates token on every POST request
# Mitigates cross-site request forgery attacks
```

### 3. Security Headers

```python
# Implemented in app/__init__.py
X-Frame-Options: SAMEORIGIN          # Prevent clickjacking
X-XSS-Protection: 1; mode=block       # Enable browser XSS filter
X-Content-Type-Options: nosniff       # Prevent MIME sniffing
Content-Security-Policy: ...          # Restrict resource loading
```

### 4. Input Validation & Sanitization

```python
# Server-side validation (Flask-WTF)
# Real-time AJAX validation
# HTML sanitization with bleach
sanitized = bleach.clean(user_input, tags=[], attributes={})
```

### 5. File Upload Security

```python
# Filename sanitization
filename = secure_filename(file.filename)

# File size limits (300MB max)
MAX_CONTENT_LENGTH = 314572800

# Path traversal prevention
validate_filename(filename)  # Reject '../', etc.

# Malware scanning before processing
scan_file_virustotal(file_path, api_key)
```

### 6. Database Security

```python
# Parameterized queries via SQLAlchemy ORM
user = User.query.filter_by(email=email).first()

# No raw SQL injection vulnerabilities
# Automatic escaping and validation
```

### 7. Error Handling

```python
# Custom error pages (404, 500)
# No sensitive information in error messages
# Errors logged server-side only
```

---

## 🎓 Educational Value

### Curriculum Alignment

This project covers key concepts from:
- **Network Security:** Encryption, key management, secure communications
- **Application Security:** Authentication, authorization, input validation
- **Cryptography:** Symmetric encryption (AES), key derivation (PBKDF2)
- **Web Security:** CSRF, XSS, SQL injection prevention
- **API Integration:** RESTful APIs, authentication, rate limiting
- **Software Engineering:** MVC pattern, modular design, documentation

### Demonstration Scenarios

#### Scenario 1: Malware Detection
1. Download EICAR test file (harmless malware test)
2. Upload to File Scanner
3. Observe detection by multiple antivirus engines
4. Review threat log entry

#### Scenario 2: Secure File Sharing
1. Upload sensitive document to Secure Vault
2. Encrypt with strong passphrase
3. Note file size increase (encryption overhead)
4. Decrypt and verify integrity

#### Scenario 3: Attack Prevention
1. Try XSS payload in vulnerable input field
2. See script execution (simulated)
3. Try same payload in secure input field
4. Observe sanitization and warning

#### Scenario 4: Audit Trail
1. Perform various actions (login, upload, scan)
2. Navigate to User Activity
3. Review complete audit trail
4. Note IP tracking and severity levels

### Presentation Tips

**For College Projects:**
1. **Introduction (5 min):**
   - Overview of web security challenges
   - Project objectives and scope

2. **Architecture Demo (10 min):**
   - Show project structure
   - Explain MVC pattern
   - Highlight security libraries

3. **Feature Walkthrough (15 min):**
   - Live demo of each module
   - Explain security implementations
   - Show code examples

4. **Vulnerability Analysis (10 min):**
   - Interactive demo page
   - Side-by-side comparisons
   - Q&A about attack vectors

5. **Conclusion (5 min):**
   - Learning outcomes
   - Real-world applications
   - Future enhancements

---

## ⚠️ API Rate Limits

### VirusTotal Free Tier

| Limit | Value |
|-------|-------|
| Requests per minute | 4 |
| Requests per day | 500 |
| Request per month | 15,500 |

**Implications:**
- Scanning 4 files requires ~1 minute (15s between requests)
- Sufficient for classroom demos and testing
- For production, consider premium API

**Handling Rate Limits:**
- Application includes 15-second waits between polls
- Error messages indicate rate limit issues
- Implement request queuing for bulk scans

---

## 🐛 Troubleshooting

### Issue: VirusTotal API Key Error

**Symptom:** "VirusTotal API key not configured"

**Solution:**
1. Verify `.env` file exists
2. Check `VT_API_KEY` is set correctly
3. Restart Flask application
4. Test API key at virustotal.com

### Issue: File Upload Too Large

**Symptom:** "413 Request Entity Too Large"

**Solution:**
1. Check file size (max 300MB)
2. Verify `MAX_CONTENT_LENGTH` in `.env`
3. Restart server after config changes

### Issue: Decryption Fails

**Symptom:** "Decryption failed. Incorrect passphrase"

**Solution:**
- Passphrase is case-sensitive and must match exactly
- No way to recover without correct passphrase (by design)
- This demonstrates importance of key management

### Issue: Database Locked

**Symptom:** "database is locked"

**Solution:**
- SQLite limitation with concurrent writes
- For production, use PostgreSQL or MySQL
- Restart application to clear locks

### Issue: Import Errors

**Symptom:** `ModuleNotFoundError`

**Solution:**
```bash
# Verify virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Port Already in Use

**Symptom:** "Address already in use"

**Solution:**
```bash
# Windows: Find and kill process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:5000 | xargs kill -9

# Or use different port:
flask run --port 5001
```

---

## 🚀 Future Enhancements

### Planned Features

1. **Two-Factor Authentication (2FA)**
   - TOTP-based 2FA (Google Authenticator)
   - SMS-based verification
   - Backup codes

2. **Advanced File Scanning**
   - Multiple AV engine support
   - Custom YARA rules
   - Hash-based reputation checks

3. **Encryption Improvements**
   - Public key cryptography (RSA/ECC)
   - Key escrow for recovery
   - File versioning

4. **Enhanced Monitoring**
   - Real-time dashboard with WebSockets
   - Email alerts for critical events
   - Export logs to SIEM systems

5. **Performance Optimizations**
   - Redis caching
   - Celery for async tasks
   - CDN integration

6. **Docker Support**
   - Dockerfile for containerization
   - Docker Compose for multi-service setup
   - Kubernetes deployment configs

### Contributing Ideas

Students can extend this project:
- Add more vulnerability demos (XXE, SSRF, etc.)
- Implement API rate limiting middleware
- Create mobile app frontend
- Add blockchain-based audit trail
- Integrate with other security APIs
- Build CI/CD pipeline with security scans

---

## 🤝 Contributing

This is an educational project. Contributions are welcome!

### How to Contribute

1. Fork the repository
2. Create feature branch (`git checkout -b feature/YourFeature`)
3. Commit changes (`git commit -m 'Add YourFeature'`)
4. Push to branch (`git push origin feature/YourFeature`)
5. Open Pull Request

### Contribution Guidelines

- Follow PEP 8 style guide for Python
- Add comments explaining security concepts
- Update documentation for new features
- Test thoroughly before submitting
- Focus on educational value

---

## 📄 License

This project is created for educational purposes.

**MIT License**

```
Copyright (c) 2025 CyberShield Pro

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 📞 Support & Contact

### For Students

- Review code comments for detailed explanations
- Check troubleshooting section for common issues
- Experiment with different attack vectors in demo page
- Use this as foundation for your own security projects

### Resources

- **Flask Documentation:** [flask.palletsprojects.com](https://flask.palletsprojects.com/)
- **OWASP Top 10:** [owasp.org/www-project-top-ten](https://owasp.org/www-project-top-ten/)
- **VirusTotal API Docs:** [developers.virustotal.com](https://developers.virustotal.com/)
- **Cryptography Library:** [cryptography.io](https://cryptography.io/)

---

## 🎉 Acknowledgments

- **VirusTotal** for providing free API access for educational use
- **OWASP** for comprehensive security resources
- **Flask** community for excellent documentation
- **Font Awesome** for icons
- **Google Fonts** for typography

---

## 📸 Screenshots

### Login Page
Modern authentication interface with demo credentials displayed.

### User Dashboard
Overview of encrypted files, threat scans, and recent activity.

### File Scanner
Drag-and-drop file upload with real-time progress and detailed scan results.

### Secure Vault
File encryption interface with passphrase management and decryption.

### Vulnerabilities Demo
Side-by-side comparison of vulnerable vs. secure code implementations.

### Admin Dashboard
System-wide statistics and management capabilities.

---

## 🎯 Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] VirusTotal API key obtained
- [ ] `.env` file created and configured
- [ ] Application started (`python run.py`)
- [ ] Browser opened to `http://localhost:5000`
- [ ] Logged in with demo credentials
- [ ] Tested file scanner with sample file
- [ ] Encrypted and decrypted a test file
- [ ] Explored vulnerabilities demo
- [ ] Reviewed admin dashboard (if using admin account)

---

**Happy Learning! 🎓🔒**

*CyberShield Pro - Empowering the next generation of cybersecurity professionals.*
