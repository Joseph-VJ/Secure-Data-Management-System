"""
Cryptographic utilities for AES-GCM encryption and key derivation.
"""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from .logging_config import logger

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
