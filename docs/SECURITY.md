# Security Architecture and Threat Analysis

This document describes the security controls, cryptographic design, defensive measures, and acknowledged architectural boundaries of the **Login and Signup System**.

---

## 1. Cryptographic Design

### Password Hashing (PBKDF2-HMAC-SHA256)
- **Algorithm:** PBKDF2 (Password-Based Key Derivation Function 2) using HMAC with SHA-256 (`hashlib.pbkdf2_hmac`).
- **Iteration Count:** `600,000` iterations for production hashes (aligned with OWASP recommendations).
- **Salt Generation:** 16 bytes (128 bits) of cryptographically strong pseudo-random bytes generated using `secrets.token_bytes()`. Every registered user receives a distinct, unique salt.
- **Storage Format:** Standard encoded string:
  ```text
  pbkdf2_sha256$<iterations>$<salt_hex>$<derived_hash_hex>
  ```
  Example:
  ```text
  pbkdf2_sha256$600000$cdb3d70518497681e91d0c10d5df98dc$7ec84ff7a90371e509a2a4e81f8be0ca7200ad1193652e47dcf7d45303f152d2
  ```
- **Plaintext Passwords:** Plaintext passwords are never persisted to the SQLite database, stored in log files, or printed to terminal consoles.

---

## 2. Digest Verification & Side-Channel Defenses

### Digest Comparison (`hmac.compare_digest`)
- During password verification, the stored salt and iteration count are dynamically parsed and validated against strict minimum and maximum bounds (`10,000` to `2,000,000` iterations).
- The candidate password is hashed using the parsed salt and iterations.
- Digest comparison is performed using Python's standard `hmac.compare_digest(derived_hash, expected_hash)`:
  - **Purpose:** Avoids content-dependent early exits during comparison, reducing timing side-channel leakage during digest verification.
  - **Length Considerations:** Because digest lengths may still be observable, the application strictly verifies that both candidate and expected digests are fixed 32-byte digests (`HASH_LENGTH_BYTES = 32`) before comparison.
  - **Environment Scope:** While this mitigates byte-by-byte comparison timing discrepancies, it does not eliminate all possible execution timing side-channels across the underlying operating system or runtime environment.

### Username Enumeration Mitigation (Dummy Password Verification)
- **Problem:** In traditional authentication workflows, querying a non-existent username returns immediately (~0.1 ms), while verifying an incorrect password for an existing user executes PBKDF2 hashing (~270 ms). This response-time discrepancy allows an adversary to enumerate valid accounts.
- **Implemented Mitigation:**
  - When `authenticate_user()` finds no database record for a supplied username (`row is None`), it executes `security.verify_password(password, DUMMY_PASSWORD_HASH)`.
  - `DUMMY_PASSWORD_HASH` is a valid, precomputed PBKDF2 record utilizing the exact same production parameters (`600,000` iterations).
  - The verification result is ignored; authentication always fails with the standard generic error: `"Invalid username or password."`.
  - No database activity records are written for non-existent users, avoiding foreign key constraint failures or database pollution.

---

## 3. Application-Level Rate Limiting & Account Lockout

- **Policy Parameters:**
  - `MAX_FAILED_ATTEMPTS`: 5 consecutive failures.
  - `LOCKOUT_DURATION_MINUTES`: 5 minutes (300 seconds).
- **Mechanism:**
  - Each incorrect password attempt for an existing account increments `failed_attempts` and writes a `LOGIN_FAILED` event to `login_activity`.
  - Upon the 5th consecutive failure, the account's `locked_until` field is set to `now + 300 seconds`, and an `ACCOUNT_LOCKED` event is logged.
  - Attempts during active lockout are rejected immediately, do not increment the failure counter, and display the exact remaining time until expiry.
  - Once the 5-minute lockout expires, providing the correct password resets `failed_attempts` to 0, clears `locked_until`, and records `LOGIN_SUCCESS`.

---

## 4. Session Isolation & In-Memory Secrets

- **Session Dictionary (`App.session`):**
  - Contains strictly non-sensitive identity metadata:
    - `user_id` (integer)
    - `username` (string)
    - `created_at` (ISO-8601 string)
    - `previous_login_at` (ISO-8601 string or None)
    - `is_active` (integer)
    - `session_started_at` (ISO-8601 string)
  - Plaintext passwords, cryptographic salts, and password hashes are never placed into `App.session`.
- **Navigation Guard:**
  - `App.show_screen()` checks `App.is_authenticated()` before allowing access to `DashboardScreen`, `ActivityScreen`, or `SettingsScreen`.
  - Any unauthenticated access attempt triggers automatic redirection to `LoginScreen`.
- **Session Termination (Logout):**
  - Logging out invokes `App.clear_session()`, resetting all session keys to `None`, destroying active screen frames, and returning the user to `LoginScreen`.

---

## 5. Explicit Limitations & Out-of-Scope Risks

The application is designed as a standalone, single-node desktop program. Users and evaluators should be aware of the following architectural boundaries:

1. **Unencrypted Database at Rest:**
   - The SQLite database file (`data/app.db`) is stored as a standard unencrypted file on the local filesystem.
   - Anyone with filesystem read access can inspect the SQLite tables and extract password hash records.
   - Protection against raw file theft relies entirely on operating-system access controls and full-disk encryption (e.g., Windows BitLocker).
2. **Offline Hash Cracking:**
   - Account lockout is an application-level rate-limiting defense against online guessing on the running application.
   - It does **not** protect against offline dictionary or brute-force cracking if an attacker exfiltrates the SQLite database file and attacks the PBKDF2 hashes using GPU clusters.
3. **Deliberate Account Lockout (Denial of Service):**
   - Because lockouts are triggered based on the account username, an unauthorized party who knows a target username could deliberately submit 5 incorrect passwords to temporarily lock that user out for 5 minutes.
4. **Direct Database Modification:**
   - Account lockout does not protect against an attacker who directly modifies the SQLite database using external tools (e.g., executing `UPDATE users SET locked_until = NULL;`).
5. **Memory Zeroization in CPython:**
   - Clearing GUI entry widgets and reassigning local variables drops references to password strings, enabling garbage collection.
   - However, in standard CPython, immutable string objects (`str`) cannot be explicitly zeroized or overwritten in process memory buffers. Memory forensics or process core dumps could theoretically contain remnant password strings until memory pages are reclaimed by the operating system.
