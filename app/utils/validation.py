"""
Input validation and sanitization utilities.
"""
import re
import bleach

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
