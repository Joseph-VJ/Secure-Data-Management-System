"""
VirusTotal API integration for file scanning.
"""
import os
import time
import hashlib
import requests
from datetime import datetime
from .logging_config import logger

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
