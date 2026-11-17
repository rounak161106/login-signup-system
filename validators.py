"""
Input Validation and Password Strength Calculation.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- validate_username(username): Validates format, length, and allowed characters.
- validate_password(password): Validates complexity and policy requirements.
- calculate_password_strength(password): Computes numeric score (0-100), label, and color.
"""

import re
import string
from typing import List, Tuple
from config import (
    COLOR_BORDER,
    COLOR_ERROR,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    MAX_USERNAME_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_USERNAME_LENGTH,
)

# Amber color for 'Fair' strength
COLOR_FAIR: str = "#F59E0B"
COLOR_GOOD: str = "#2563EB"

# Regex for allowed username characters: letters, numbers, and underscores
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]+$")


def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validates a username against policy constraints.
    
    Rules:
    - Must not be empty.
    - Must be between MIN_USERNAME_LENGTH (3) and MAX_USERNAME_LENGTH (20) characters.
    - Must contain only letters (a-z, A-Z), numbers (0-9), and underscores (_).
    - No spaces or other special punctuation allowed.
    
    Returns (is_valid, error_message). If valid, error_message is empty.
    """
    if not isinstance(username, str):
        return False, "Username must be a text string."

    trimmed = username.strip()

    if not trimmed:
        return False, "Username cannot be empty."

    # Check for whitespace inside the username
    if " " in username:
        return False, "Username cannot contain spaces."

    if len(username) < MIN_USERNAME_LENGTH:
        return False, f"Username must be at least {MIN_USERNAME_LENGTH} characters."

    if len(username) > MAX_USERNAME_LENGTH:
        return False, f"Username cannot exceed {MAX_USERNAME_LENGTH} characters."

    if not USERNAME_REGEX.match(username):
        return False, "Username can only contain letters, numbers, and underscores."

    return True, ""


def get_password_policy_status(password: str) -> dict:
    """
    Evaluates individual mandatory password requirements against policy.

    Returns a dictionary mapping requirement keys to boolean satisfaction:
    - 'length': bool (>= MIN_PASSWORD_LENGTH)
    - 'uppercase': bool (contains >= 1 uppercase letter)
    - 'lowercase': bool (contains >= 1 lowercase letter)
    - 'digit': bool (contains >= 1 digit)
    - 'special': bool (contains >= 1 special punctuation symbol)
    """
    if not isinstance(password, str):
        return {
            "length": False,
            "uppercase": False,
            "lowercase": False,
            "digit": False,
            "special": False,
        }
    special_chars = set(string.punctuation)
    return {
        "length": len(password) >= MIN_PASSWORD_LENGTH,
        "uppercase": any(c.isupper() for c in password),
        "lowercase": any(c.islower() for c in password),
        "digit": any(c.isdigit() for c in password),
        "special": any(c in special_chars for c in password),
    }


def validate_password(password: str) -> Tuple[bool, List[str]]:
    """
    Validates a password against security policy requirements.
    
    Rules:
    - At least MIN_PASSWORD_LENGTH (8) characters long.
    - At least one uppercase letter (A-Z).
    - At least one lowercase letter (a-z).
    - At least one digit (0-9).
    - At least one special character (!@#$%^&* etc.).
    
    Returns (is_valid, missing_requirements_list).
    Note: Password is never modified or trimmed to preserve user intent.
    """
    if not isinstance(password, str):
        return False, ["Password must be a text string."]

    status = get_password_policy_status(password)
    missing: List[str] = []

    if not status["length"]:
        missing.append(f"At least {MIN_PASSWORD_LENGTH} characters long")

    if not status["uppercase"]:
        missing.append("At least one uppercase letter (A-Z)")

    if not status["lowercase"]:
        missing.append("At least one lowercase letter (a-z)")

    if not status["digit"]:
        missing.append("At least one digit (0-9)")

    if not status["special"]:
        missing.append("At least one special character (!@#$%^&*)")

    is_valid = len(missing) == 0
    return is_valid, missing


def calculate_password_strength(password: str) -> Tuple[int, str, str]:
    """
    Calculates a visual password strength score, label, and color.
    
    Returns:
    - score: Integer between 0 and 100.
    - label: 'Weak', 'Fair', 'Good', or 'Strong'.
    - color: Hex color string for UI progress bar and text.
    
    Policy-Aware Rules:
    - A password failing mandatory policy requirements is NEVER classified as Good or Strong.
    - 'Good' requires the password to satisfy all mandatory policy requirements.
    - 'Strong' requires the password to satisfy all mandatory requirements and reach the strong threshold (score >= 85).
    - Numeric score is preserved independently for progress bar visualization.
    """
    if not password or not isinstance(password, str):
        return 0, "Weak", COLOR_BORDER

    score = 0
    length = len(password)

    # 1. Length scoring (max 40 pts)
    if length >= 16:
        score += 40
    elif length >= 12:
        score += 30
    elif length >= 8:
        score += 20
    elif length >= 5:
        score += 10
    else:
        score += 5

    # 2. Character diversity scoring (max 60 pts)
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in string.punctuation for c in password)

    if has_lower:
        score += 15
    if has_upper:
        score += 15
    if has_digit:
        score += 15
    if has_special:
        score += 15

    # Clamp score to 0..100
    score = max(0, min(100, score))

    # 3. Check mandatory policy satisfaction
    meets_policy, _ = validate_password(password)

    # 4. Policy-aware label and color mapping
    if not meets_policy:
        # Failing mandatory requirements: capped at Fair
        if score < 40:
            label = "Weak"
            color = COLOR_ERROR
        else:
            label = "Fair"
            color = COLOR_FAIR
    else:
        # Meets all policy requirements: eligible for Good or Strong
        if score >= 85:
            label = "Strong"
            color = COLOR_SUCCESS
        else:
            label = "Good"
            color = COLOR_GOOD

    return score, label, color
