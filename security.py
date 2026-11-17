"""
Security and Cryptography Foundation for Login and Signup System.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Cryptographic salt generation via secrets.token_bytes.
- PBKDF2-HMAC-SHA256 password hashing.
- Encoded string formatting (pbkdf2_sha256$iterations$salt$hash).
- Dynamic iteration extraction and strict validation during verification.
- Digest comparison using hmac.compare_digest to avoid content-dependent early exits during comparison.
"""

import hashlib
import hmac
import secrets
from config import (
    DEFAULT_PBKDF2_ITERATIONS,
    HASH_LENGTH_BYTES,
    MAX_PBKDF2_ITERATIONS,
    MIN_PBKDF2_ITERATIONS,
    PBKDF2_ALGORITHM,
    SALT_LENGTH_BYTES,
)


def hash_password(
    password: str, iterations: int = DEFAULT_PBKDF2_ITERATIONS
) -> str:
    """
    Hashes a plaintext password using PBKDF2-HMAC-SHA256.
    
    Generates a unique 16-byte random salt using secrets.token_bytes().
    Returns an encoded string in the format:
    pbkdf2_sha256$<iterations>$<salt_hex>$<derived_hash_hex>
    """
    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    salt = secrets.token_bytes(SALT_LENGTH_BYTES)
    derived_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )

    salt_hex = salt.hex()
    hash_hex = derived_hash.hex()

    return f"{PBKDF2_ALGORITHM}${iterations}${salt_hex}${hash_hex}"


def verify_password(password: str, stored_record: str) -> bool:
    """
    Verifies a plaintext password against a stored PBKDF2 hash record.
    
    Dynamically extracts:
    - Algorithm identifier (must match 'pbkdf2_sha256')
    - Iteration count (bounded by MIN_PBKDF2_ITERATIONS and MAX_PBKDF2_ITERATIONS)
    - Salt (must decode to exactly SALT_LENGTH_BYTES)
    - Expected digest (must decode to exactly HASH_LENGTH_BYTES)
    
    Uses hmac.compare_digest() to compare derived and expected digests without
    content-dependent early exits, reducing timing side-channel leakage during
    digest verification. Because digest lengths may still be observable, this
    application compares fixed-length digests (HASH_LENGTH_BYTES = 32 bytes)
    after strict length validation. Note that while this mitigates byte-by-byte
    comparison timing discrepancies, it does not eliminate all possible
    execution timing side-channels across the host or runtime environment.
    
    Safely returns False on malformed records, bad types, or invalid data.
    """
    if not isinstance(password, str) or not isinstance(stored_record, str):
        return False

    try:
        parts = stored_record.split("$")
        if len(parts) != 4:
            return False

        algorithm, iterations_str, salt_hex, expected_hash_hex = parts

        # 1. Validate algorithm
        if algorithm != PBKDF2_ALGORITHM:
            return False

        # 2. Validate iteration count bounds
        iterations = int(iterations_str)
        if not (MIN_PBKDF2_ITERATIONS <= iterations <= MAX_PBKDF2_ITERATIONS):
            return False

        # 3. Validate salt length (hex string length must be 2x byte length)
        if len(salt_hex) != SALT_LENGTH_BYTES * 2:
            return False
        salt = bytes.fromhex(salt_hex)
        if len(salt) != SALT_LENGTH_BYTES:
            return False

        # 4. Validate digest length
        if len(expected_hash_hex) != HASH_LENGTH_BYTES * 2:
            return False
        expected_hash = bytes.fromhex(expected_hash_hex)
        if len(expected_hash) != HASH_LENGTH_BYTES:
            return False

        # 5. Recompute derived hash using the record's own salt and iterations
        derived_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )

        # 6. Digest comparison avoiding content-dependent early exits
        return hmac.compare_digest(derived_hash, expected_hash)

    except (ValueError, TypeError, AttributeError):
        return False
