"""
CyberShield Pro: Utility Functions
Core security utilities for encryption, VirusTotal integration, and validation.

Key Features:
- AES-GCM encryption with chunked processing for large files (200MB+)
- VirusTotal API v3 integration (handles both small and large file uploads)
- Real-time input validation
- Secure logging
"""

import os
import hashlib
import logging
import json
import time
from datetime import datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import requests
import bleach
import re

# Configure logging
def setup_logging():
    """
    Configure application logging for security monitoring.
    Logs are written to both file and console.
    """
    os.makedirs('logs', exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger('CyberShield')

logger = setup_logging()

# ===========================
# Encryption/Decryption Utils
# ===========================

def derive_key(passphrase: str, salt: bytes) -> bytes:
    """
    Derive encryption key from passphrase using PBKDF2.
    
    PBKDF2 (Password-Based Key Derivation Function 2):
    - Applies SHA-256 100,000 times (computational cost)
    - Makes brute-force attacks significantly harder
    - Salt ensures same password produces different keys
    
    Args:
        passphrase: User-provided passphrase
        salt: Random 32-byte salt
    
    Returns:
        32-byte encryption key suitable for AES-256
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,  # 256 bits for AES-256
        salt=salt,
        iterations=100000,  # NIST recommendation
        backend=default_backend()
    )
    return kdf.derive(passphrase.encode())

def encrypt_file_chunked(input_path: str, output_path: str, passphrase: str, chunk_size: int = 64*1024):
    """
    Encrypt file using AES-GCM with chunked processing.
    
    Why Chunked Encryption?
    - Handles large files (200MB+) without loading entire file into memory
    - Memory-efficient: processes 64KB at a time
    - Suitable for production environments
    
    AES-GCM (Advanced Encryption Standard - Galois/Counter Mode):
    - Authenticated encryption (detects tampering)
    - 256-bit key strength
    - Industry standard for file encryption
    
    Args:
        input_path: Path to original file
        output_path: Path for encrypted output
        passphrase: User passphrase for key derivation
        chunk_size: Size of chunks to process (default 64KB)
    
    Returns:
        Tuple of (salt, nonce) needed for decryption
    """
    # Generate cryptographically secure random values
    salt = os.urandom(32)  # 256 bits
    nonce = os.urandom(12)  # 96 bits (recommended for GCM)
    
    # Derive encryption key from passphrase
    key = derive_key(passphrase, salt)
    
    # Initialize AES-GCM cipher
    aesgcm = AESGCM(key)
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Encrypt file in chunks
    with open(input_path, 'rb') as infile, open(output_path, 'wb') as outfile:
        # Write salt and nonce at the beginning (needed for decryption)
        outfile.write(salt)
        outfile.write(nonce)
        
        chunk_number = 0
        while True:
            chunk = infile.read(chunk_size)
            if not chunk:
                break
            
            # Encrypt chunk with associated data (chunk number prevents reordering)
            associated_data = chunk_number.to_bytes(8, 'big')
            encrypted_chunk = aesgcm.encrypt(nonce, chunk, associated_data)
            
            # Write chunk size (for variable-length chunks) and encrypted data
            outfile.write(len(encrypted_chunk).to_bytes(4, 'big'))
            outfile.write(encrypted_chunk)
            
            chunk_number += 1
    
    logger.info(f"File encrypted successfully: {os.path.basename(input_path)} ({chunk_number} chunks)")
    return salt, nonce

def decrypt_file_chunked(encrypted_path: str, output_path: str, passphrase: str):
    """
    Decrypt file using AES-GCM with chunked processing.
    
    Args:
        encrypted_path: Path to encrypted file
        output_path: Path for decrypted output
        passphrase: User passphrase (must match encryption passphrase)
    
    Returns:
        True if successful, False if decryption fails (wrong passphrase or tampered file)
    """
    try:
        with open(encrypted_path, 'rb') as infile:
            # Read salt and nonce from file header
            salt = infile.read(32)
            nonce = infile.read(12)
            
            # Derive decryption key
            key = derive_key(passphrase, salt)
            aesgcm = AESGCM(key)
            
            # Create output directory if needed
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Decrypt file in chunks
            with open(output_path, 'wb') as outfile:
                chunk_number = 0
                while True:
                    # Read chunk size
                    chunk_size_bytes = infile.read(4)
                    if not chunk_size_bytes:
                        break
                    
                    chunk_size = int.from_bytes(chunk_size_bytes, 'big')
                    
                    # Read encrypted chunk
                    encrypted_chunk = infile.read(chunk_size)
                    if not encrypted_chunk:
                        break
                    
                    # Decrypt chunk
                    associated_data = chunk_number.to_bytes(8, 'big')
                    decrypted_chunk = aesgcm.decrypt(nonce, encrypted_chunk, associated_data)
                    outfile.write(decrypted_chunk)
                    
                    chunk_number += 1
        
        logger.info(f"File decrypted successfully: {os.path.basename(encrypted_path)}")
        return True
        
    except Exception as e:
        logger.error(f"Decryption failed: {str(e)}")
        # Clean up partial output file
        if os.path.exists(output_path):
            os.remove(output_path)
        return False

# ===========================
# VirusTotal API Integration
# ===========================

def compute_file_hash(file_path: str, algorithm: str = 'sha256') -> str:
    """
    Compute cryptographic hash of file.
    Uses chunked reading for large files.
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm (sha256, sha1, md5)
    
    Returns:
        Hexadecimal hash string
    """
    hash_obj = hashlib.new(algorithm)
    
    with open(file_path, 'rb') as f:
        # Read in 64KB chunks
        for chunk in iter(lambda: f.read(65536), b''):
            hash_obj.update(chunk)
    
    return hash_obj.hexdigest()

def scan_file_virustotal(file_path: str, api_key: str, max_retries: int = 5):
    """
    Scan file using VirusTotal API v3.
    
    Handles both small (<32MB) and large (>32MB) files:
    - Small files: Direct POST to /files
    - Large files: GET upload URL, PUT file, then retrieve report
    
    Rate Limits (Free API):
    - 4 requests per minute
    - 500 requests per day
    
    Args:
        file_path: Path to file to scan
        api_key: VirusTotal API key
        max_retries: Maximum number of retries for report retrieval
    
    Returns:
        Dictionary with scan results or error information
    """
    if not api_key or api_key == 'your_virustotal_api_key_here':
        logger.warning("VirusTotal API key not configured")
        return {
            'error': 'VirusTotal API key not configured',
            'message': 'Please add your API key to .env file'
        }
    
    file_size = os.path.getsize(file_path)
    file_hash = compute_file_hash(file_path)
    
    logger.info(f"Scanning file: {os.path.basename(file_path)} ({file_size} bytes, hash: {file_hash})")
    
    headers = {
        'x-apikey': api_key
    }
    
    try:
        # First, check if file was previously scanned using hash lookup
        lookup_url = f'https://www.virustotal.com/api/v3/files/{file_hash}'
        lookup_response = requests.get(lookup_url, headers=headers)
        
        if lookup_response.status_code == 200:
            logger.info("File found in VirusTotal database (previous scan)")
            return parse_virustotal_response(lookup_response.json())
        
        # File not in database, need to upload
        # Different handling for files larger than 32MB
        if file_size > 32 * 1024 * 1024:  # 32MB
            logger.info("Large file detected (>32MB), using upload URL method")
            scan_id = upload_large_file_virustotal(file_path, headers)
        else:
            logger.info("Small file (<32MB), using direct upload")
            scan_id = upload_small_file_virustotal(file_path, headers)
        
        if not scan_id:
            return {'error': 'Upload failed'}
        
        # Wait for analysis to complete and retrieve report
        return retrieve_virustotal_report(scan_id, headers, max_retries)
        
    except requests.exceptions.RequestException as e:
        logger.error(f"VirusTotal API error: {str(e)}")
        return {'error': f'API request failed: {str(e)}'}
    except Exception as e:
        logger.error(f"VirusTotal scan error: {str(e)}")
        return {'error': f'Scan failed: {str(e)}'}

def upload_small_file_virustotal(file_path: str, headers: dict) -> str:
    """
    Upload small file (<32MB) directly to VirusTotal.
    
    Returns:
        Analysis ID for report retrieval
    """
    url = 'https://www.virustotal.com/api/v3/files'
    
    with open(file_path, 'rb') as f:
        files = {'file': (os.path.basename(file_path), f)}
        response = requests.post(url, headers=headers, files=files, timeout=300)
    
    if response.status_code == 200:
        data = response.json()
        return data['data']['id']
    else:
        logger.error(f"Upload failed: {response.status_code} - {response.text}")
        return None

def upload_large_file_virustotal(file_path: str, headers: dict) -> str:
    """
    Upload large file (>32MB) to VirusTotal using upload URL.
    
    Process:
    1. Request upload URL
    2. PUT file to that URL
    3. Return analysis ID
    
    Returns:
        Analysis ID for report retrieval
    """
    # Step 1: Get upload URL
    url = 'https://www.virustotal.com/api/v3/files/upload_url'
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        logger.error(f"Failed to get upload URL: {response.status_code}")
        return None
    
    upload_url = response.json()['data']
    
    # Step 2: Upload file to the provided URL
    logger.info("Uploading large file to VirusTotal...")
    
    with open(file_path, 'rb') as f:
        files = {'file': (os.path.basename(file_path), f)}
        upload_response = requests.post(upload_url, headers=headers, files=files, timeout=600)
    
    if upload_response.status_code == 200:
        data = upload_response.json()
        return data['data']['id']
    else:
        logger.error(f"Large file upload failed: {upload_response.status_code}")
        return None

def retrieve_virustotal_report(analysis_id: str, headers: dict, max_retries: int = 5):
    """
    Retrieve analysis report from VirusTotal.
    Polls until analysis is complete.
    
    Args:
        analysis_id: ID returned from upload
        headers: API headers
        max_retries: Maximum polling attempts
    
    Returns:
        Parsed scan results
    """
    url = f'https://www.virustotal.com/api/v3/analyses/{analysis_id}'
    
    for attempt in range(max_retries):
        time.sleep(15)  # Wait between requests (rate limit: 4/min)
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            status = data['data']['attributes']['status']
            
            if status == 'completed':
                logger.info("Analysis completed")
                return parse_virustotal_response(data)
            else:
                logger.info(f"Analysis in progress... (attempt {attempt + 1}/{max_retries})")
        else:
            logger.error(f"Report retrieval failed: {response.status_code}")
    
    return {'error': 'Analysis timeout - please try again later'}

def parse_virustotal_response(data: dict) -> dict:
    """
    Parse VirusTotal API response into readable format.
    
    Returns:
        Dictionary with scan results including detection ratio, threat level, etc.
    """
    try:
        attributes = data['data']['attributes']
        stats = attributes.get('stats', {})
        
        malicious = stats.get('malicious', 0)
        suspicious = stats.get('suspicious', 0)
        harmless = stats.get('harmless', 0)
        undetected = stats.get('undetected', 0)
        total = malicious + suspicious + harmless + undetected
        
        # Determine threat level
        if malicious > 0:
            threat_level = 'malicious'
        elif suspicious > 0:
            threat_level = 'suspicious'
        else:
            threat_level = 'safe'
        
        # Get detailed engine results
        results = attributes.get('results', {})
        engine_results = []
        
        for engine, result in results.items():
            if result['category'] in ['malicious', 'suspicious']:
                engine_results.append({
                    'engine': engine,
                    'category': result['category'],
                    'result': result.get('result', 'Unknown')
                })
        
        return {
            'success': True,
            'detection_ratio': f"{malicious + suspicious}/{total}",
            'threat_level': threat_level,
            'stats': {
                'malicious': malicious,
                'suspicious': suspicious,
                'harmless': harmless,
                'undetected': undetected
            },
            'engine_results': engine_results[:10],  # Top 10 detections
            'scan_date': attributes.get('date', datetime.utcnow().isoformat())
        }
        
    except Exception as e:
        logger.error(f"Error parsing VirusTotal response: {str(e)}")
        return {'error': f'Failed to parse results: {str(e)}'}

# ===========================
# Input Validation & Sanitization
# ===========================

def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent XSS attacks.
    Uses bleach library to strip dangerous HTML/JavaScript.
    
    Args:
        text: User input string
    
    Returns:
        Sanitized string safe for display
    """
    # Remove all HTML tags and attributes
    cleaned = bleach.clean(text, tags=[], attributes={}, strip=True)
    return cleaned

def check_suspicious_patterns(text: str) -> dict:
    """
    Check input for suspicious patterns indicating attack attempts.
    Used for real-time validation feedback.
    
    Detects:
    - SQL Injection keywords
    - XSS attempts
    - Path traversal
    - Command injection
    
    Returns:
        Dictionary with 'safe' boolean and 'warnings' list
    """
    warnings = []
    
    # SQL Injection patterns
    sql_patterns = [
        r"('|(\\')|(;)|(--)|(\\)|(\/\*))",
        r'\b(union|select|insert|update|delete|drop|create|alter|exec|execute)\b',
        r'\b(or|and)\s+[\d\w]+\s*=\s*[\d\w]+',
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            warnings.append("Possible SQL injection detected")
            break
    
    # XSS patterns
    xss_patterns = [
        r'<script[^>]*>',
        r'javascript:',
        r'onerror\s*=',
        r'onload\s*=',
        r'<iframe',
        r'<object',
        r'<embed'
    ]
    
    for pattern in xss_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            warnings.append("Possible XSS attempt detected")
            break
    
    # Path traversal
    if '../' in text or '..\\' in text:
        warnings.append("Path traversal detected")
    
    # Command injection
    command_patterns = [r'[;&|`$]', r'\$\(', r'>\s*/', r'<\s*/']
    
    for pattern in command_patterns:
        if re.search(pattern, text):
            warnings.append("Possible command injection detected")
            break
    
    return {
        'safe': len(warnings) == 0,
        'warnings': warnings
    }

def validate_filename(filename: str) -> bool:
    """
    Validate uploaded filename for security.
    
    Checks:
    - No path traversal characters
    - Reasonable length
    - Valid characters only
    
    Returns:
        True if filename is safe
    """
    if not filename:
        return False
    
    # Check for path traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return False
    
    # Check length
    if len(filename) > 255:
        return False
    
    # Check for valid characters (alphanumeric, dash, underscore, dot)
    if not re.match(r'^[\w\-. ]+$', filename):
        return False
    
    return True
