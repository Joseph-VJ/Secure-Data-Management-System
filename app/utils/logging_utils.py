"""
CyberShield Pro: Logging Utilities
"""
import os
import logging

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

# Initialize logger instance
logger = setup_logging()
