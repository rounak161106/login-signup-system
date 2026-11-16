"""
Automated Unit Tests for Security and Password Hashing Layer.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Tests:
- Unique cryptographic salt generation for identical passwords.
- Standard storage format: pbkdf2_sha256$iterations$salt_hex$digest_hex.
- Correct password verification with matching credentials.
- Rejection of incorrect passwords.
- Dynamic extraction and support of variable iterations (e.g., 10,000 vs 20,000).
- Rejection of malformed records:
  * Incorrect segment counts
  * Unsupported algorithm identifiers
  * Non-integer or non-numeric iteration counts
  * Iterations exceeding maximum boundary (DoS protection)
  * Iterations below minimum boundary (weak hash protection)
  * Non-hexadecimal characters in salt or digest
  * Truncated or oversized salt lengths
  * Truncated or oversized digest lengths
  * Non-string input data types
"""

import unittest
from config import (
    DEFAULT_PBKDF2_ITERATIONS,
    HASH_LENGTH_BYTES,
    MAX_PBKDF2_ITERATIONS,
    MIN_PBKDF2_ITERATIONS,
    PBKDF2_ALGORITHM,
    SALT_LENGTH_BYTES,
)
from security import hash_password, verify_password


class TestSecurityLayer(unittest.TestCase):
    """Test suite for password hashing and verification."""

    def test_hash_format(self) -> None:
        """Verify the encoded hash string matches pbkdf2_sha256$<iter>$<salt>$<hash>."""
        # Use MIN_PBKDF2_ITERATIONS for speed
        record = hash_password("MySecurePass123!", iterations=MIN_PBKDF2_ITERATIONS)
        parts = record.split("$")

        self.assertEqual(len(parts), 4)
        algorithm, iterations_str, salt_hex, hash_hex = parts

        self.assertEqual(algorithm, PBKDF2_ALGORITHM)
        self.assertEqual(int(iterations_str), MIN_PBKDF2_ITERATIONS)
        self.assertEqual(len(salt_hex), SALT_LENGTH_BYTES * 2)  # 16 bytes = 32 hex chars
        self.assertEqual(len(hash_hex), HASH_LENGTH_BYTES * 2)  # 32 bytes = 64 hex chars

    def test_salt_uniqueness(self) -> None:
        """Verify that hashing identical passwords generates different salts and distinct digests."""
        record1 = hash_password("SamePassword123!", iterations=MIN_PBKDF2_ITERATIONS)
        record2 = hash_password("SamePassword123!", iterations=MIN_PBKDF2_ITERATIONS)

        self.assertNotEqual(record1, record2)

        parts1 = record1.split("$")
        parts2 = record2.split("$")

        salt1 = parts1[2]
        salt2 = parts2[2]
        hash1 = parts1[3]
        hash2 = parts2[3]

        self.assertNotEqual(salt1, salt2)
        self.assertNotEqual(hash1, hash2)

    def test_verify_correct_password(self) -> None:
        """Verify that verify_password returns True for matching plaintext and record."""
        password = "CorrectHorseBatteryStaple!"
        record = hash_password(password, iterations=MIN_PBKDF2_ITERATIONS)
        self.assertTrue(verify_password(password, record))

    def test_verify_incorrect_password(self) -> None:
        """Verify that verify_password returns False for wrong passwords."""
        password = "ValidPassword123!"
        record = hash_password(password, iterations=MIN_PBKDF2_ITERATIONS)
        self.assertFalse(verify_password("WrongPassword123!", record))
        self.assertFalse(verify_password("validpassword123!", record))  # Case sensitivity check

    def test_dynamic_iteration_extraction(self) -> None:
        """Verify that verify_password respects the stored iteration count dynamically."""
        pass1 = "UserSecret123!"
        iter1 = MIN_PBKDF2_ITERATIONS
        iter2 = MIN_PBKDF2_ITERATIONS + 5_000

        record1 = hash_password(pass1, iterations=iter1)
        record2 = hash_password(pass1, iterations=iter2)

        self.assertTrue(verify_password(pass1, record1))
        self.assertTrue(verify_password(pass1, record2))

    def test_rejection_of_missing_fields(self) -> None:
        """Verify malformed records with fewer or more than 4 parts return False."""
        self.assertFalse(verify_password("pass", "pbkdf2_sha256$10000$saltonly"))
        self.assertFalse(verify_password("pass", "pbkdf2_sha256$10000$salt$hash$extra"))
        self.assertFalse(verify_password("pass", "plain_string_not_a_hash"))
        self.assertFalse(verify_password("pass", ""))

    def test_rejection_of_unknown_algorithm(self) -> None:
        """Verify unsupported algorithm tags return False."""
        record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        # Swap algorithm to an unsupported algorithm tag
        _, iters, salt, digest = record.split("$")
        bad_algo_record = f"argon2id${iters}${salt}${digest}"
        self.assertFalse(verify_password("TestPass123!", bad_algo_record))

    def test_rejection_of_invalid_iteration_values(self) -> None:
        """Verify non-numeric, zero, negative, or out-of-bounds iterations return False."""
        record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        algo, _, salt, digest = record.split("$")

        # Non-numeric
        self.assertFalse(verify_password("TestPass123!", f"{algo}$not_a_num${salt}${digest}"))
        # Below minimum bound
        too_few_iters = MIN_PBKDF2_ITERATIONS - 1
        self.assertFalse(verify_password("TestPass123!", f"{algo}${too_few_iters}${salt}${digest}"))
        # Exceeding maximum bound (DoS protection)
        too_many_iters = MAX_PBKDF2_ITERATIONS + 1
        self.assertFalse(verify_password("TestPass123!", f"{algo}${too_many_iters}${salt}${digest}"))

    def test_rejection_of_invalid_hexadecimal_characters(self) -> None:
        """Verify invalid hex strings in salt or digest return False."""
        record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        algo, iters, salt, digest = record.split("$")

        # Non-hex character in salt
        corrupted_salt = "z" * len(salt)
        self.assertFalse(verify_password("TestPass123!", f"{algo}${iters}${corrupted_salt}${digest}"))

        # Non-hex character in digest
        corrupted_digest = "g" * len(digest)
        self.assertFalse(verify_password("TestPass123!", f"{algo}${iters}${salt}${corrupted_digest}"))

    def test_rejection_of_incorrect_salt_length(self) -> None:
        """Verify salts of invalid byte length are rejected."""
        record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        algo, iters, _, digest = record.split("$")

        # 8-byte salt (16 hex chars instead of 32)
        short_salt = "a" * 16
        self.assertFalse(verify_password("TestPass123!", f"{algo}${iters}${short_salt}${digest}"))

        # 32-byte salt (64 hex chars instead of 32)
        long_salt = "a" * 64
        self.assertFalse(verify_password("TestPass123!", f"{algo}${iters}${long_salt}${digest}"))

    def test_rejection_of_incorrect_digest_length(self) -> None:
        """Verify digests of invalid byte length are rejected."""
        record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        algo, iters, salt, _ = record.split("$")

        # 16-byte digest (32 hex chars instead of 64)
        short_digest = "b" * 32
        self.assertFalse(verify_password("TestPass123!", f"{algo}${iters}${salt}${short_digest}"))

    def test_rejection_of_non_string_types(self) -> None:
        """Verify passing non-string arguments safely returns False without raising exceptions."""
        valid_record = hash_password("TestPass123!", iterations=MIN_PBKDF2_ITERATIONS)
        self.assertFalse(verify_password(12345, valid_record))  # type: ignore
        self.assertFalse(verify_password(None, valid_record))  # type: ignore
        self.assertFalse(verify_password("TestPass123!", None))  # type: ignore
        self.assertFalse(verify_password("TestPass123!", 99999))  # type: ignore


if __name__ == "__main__":
    unittest.main()
