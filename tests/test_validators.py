"""
Automated Unit Tests for Input Validators and Password Strength Calculator.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Tests:
- Username validation (empty, length limits, allowed characters, spaces, punctuation).
- Password policy validation (length, uppercase, lowercase, numbers, symbols).
- Real-time password strength calculation (scoring, tiers, color assignments).
"""

import unittest
from validators import (
    calculate_password_strength,
    get_password_policy_status,
    validate_password,
    validate_username,
)


class TestValidators(unittest.TestCase):
    """Test suite for username and password policy validation."""

    # =================================================================
    # USERNAME VALIDATION TESTS
    # =================================================================
    def test_empty_username_rejected(self) -> None:
        """Verify empty or whitespace-only usernames are rejected."""
        valid, msg = validate_username("")
        self.assertFalse(valid)
        self.assertIn("cannot be empty", msg)

        valid_space, msg_space = validate_username("   ")
        self.assertFalse(valid_space)
        self.assertIn("cannot be empty", msg_space)

    def test_too_short_username_rejected(self) -> None:
        """Verify usernames shorter than 3 characters are rejected."""
        valid, msg = validate_username("ab")
        self.assertFalse(valid)
        self.assertIn("at least 3 characters", msg)

    def test_too_long_username_rejected(self) -> None:
        """Verify usernames longer than 20 characters are rejected."""
        valid, msg = validate_username("a" * 21)
        self.assertFalse(valid)
        self.assertIn("cannot exceed 20 characters", msg)

    def test_username_with_spaces_rejected(self) -> None:
        """Verify usernames containing spaces are rejected."""
        valid, msg = validate_username("john doe")
        self.assertFalse(valid)
        self.assertIn("cannot contain spaces", msg)

    def test_username_with_disallowed_punctuation_rejected(self) -> None:
        """Verify symbols like @, ., -, !, # are rejected in usernames."""
        disallowed = ["user@name", "user.name", "user-name", "user!", "user#123"]
        for name in disallowed:
            valid, msg = validate_username(name)
            self.assertFalse(valid, f"Expected '{name}' to be rejected.")
            self.assertIn("letters, numbers, and underscores", msg)

    def test_valid_usernames_accepted(self) -> None:
        """Verify valid alphanumeric and underscored usernames are accepted."""
        valid_names = ["rounak", "RounakPrasad", "user_123", "abc", "john_doe_99"]
        for name in valid_names:
            valid, msg = validate_username(name)
            self.assertTrue(valid, f"Expected '{name}' to be accepted. Got error: {msg}")
            self.assertEqual(msg, "")

    # =================================================================
    # PASSWORD POLICY VALIDATION TESTS
    # =================================================================
    def test_empty_password_rejected(self) -> None:
        """Verify empty password fails validation."""
        valid, missing = validate_password("")
        self.assertFalse(valid)
        self.assertTrue(len(missing) > 0)

    def test_too_short_password_rejected(self) -> None:
        """Verify password shorter than 8 characters is rejected."""
        valid, missing = validate_password("Ab1!")
        self.assertFalse(valid)
        self.assertTrue(any("at least 8 characters" in m.lower() for m in missing))

    def test_password_missing_uppercase_rejected(self) -> None:
        """Verify password without uppercase letters is rejected."""
        valid, missing = validate_password("password123!")
        self.assertFalse(valid)
        self.assertTrue(any("uppercase" in m.lower() for m in missing))

    def test_password_missing_lowercase_rejected(self) -> None:
        """Verify password without lowercase letters is rejected."""
        valid, missing = validate_password("PASSWORD123!")
        self.assertFalse(valid)
        self.assertTrue(any("lowercase" in m.lower() for m in missing))

    def test_password_missing_digit_rejected(self) -> None:
        """Verify password without numeric digits is rejected."""
        valid, missing = validate_password("PasswordSafe!")
        self.assertFalse(valid)
        self.assertTrue(any("digit" in m.lower() for m in missing))

    def test_password_missing_special_char_rejected(self) -> None:
        """Verify password without special symbols is rejected."""
        valid, missing = validate_password("Password123")
        self.assertFalse(valid)
        self.assertTrue(any("special character" in m.lower() for m in missing))

    def test_fully_valid_password_accepted(self) -> None:
        """Verify password meeting all criteria passes validation."""
        valid, missing = validate_password("SecurePass123!")
        self.assertTrue(valid)
        self.assertEqual(len(missing), 0)

    def test_get_password_policy_status_empty(self) -> None:
        """Verify get_password_policy_status on empty password returns all False."""
        status = get_password_policy_status("")
        self.assertFalse(status["length"])
        self.assertFalse(status["uppercase"])
        self.assertFalse(status["lowercase"])
        self.assertFalse(status["digit"])
        self.assertFalse(status["special"])

    def test_get_password_policy_status_selective_satisfaction(self) -> None:
        """Verify get_password_policy_status accurately reflects partial rule satisfaction."""
        status = get_password_policy_status("abc")
        self.assertFalse(status["length"])
        self.assertFalse(status["uppercase"])
        self.assertTrue(status["lowercase"])
        self.assertFalse(status["digit"])
        self.assertFalse(status["special"])

        status2 = get_password_policy_status("ABCDEFGH")
        self.assertTrue(status2["length"])
        self.assertTrue(status2["uppercase"])
        self.assertFalse(status2["lowercase"])
        self.assertFalse(status2["digit"])
        self.assertFalse(status2["special"])

        status3 = get_password_policy_status("ValidPass1!")
        self.assertTrue(status3["length"])
        self.assertTrue(status3["uppercase"])
        self.assertTrue(status3["lowercase"])
        self.assertTrue(status3["digit"])
        self.assertTrue(status3["special"])

    # =================================================================
    # PASSWORD STRENGTH CALCULATOR TESTS
    # =================================================================
    def test_empty_password_strength(self) -> None:
        """Verify empty password produces score 0 and Weak label."""
        score, label, _ = calculate_password_strength("")
        self.assertEqual(score, 0)
        self.assertEqual(label, "Weak")

    def test_weak_password_strength(self) -> None:
        """Verify weak passwords produce score < 40 and label Weak."""
        score, label, _ = calculate_password_strength("abc")
        self.assertLess(score, 40)
        self.assertEqual(label, "Weak")

    def test_fair_password_strength(self) -> None:
        """Verify medium passwords produce Fair label."""
        score, label, color = calculate_password_strength("password123")
        self.assertTrue(40 <= score < 65)
        self.assertEqual(label, "Fair")
        self.assertEqual(color, "#F59E0B")

    def test_short_password_with_all_four_classes_not_good_or_strong(self) -> None:
        """Verify short password with all 4 classes is NOT labeled Good or Strong."""
        score, label, color = calculate_password_strength("Ab1!")
        # Length 4 fails mandatory 8-character policy
        self.assertNotIn(label, ["Good", "Strong"])
        self.assertEqual(label, "Fair")
        self.assertEqual(color, "#F59E0B")
        self.assertTrue(0 <= score <= 100)

    def test_long_password_missing_required_class_not_good_or_strong(self) -> None:
        """Verify long password missing a required class (digits) is NOT Good or Strong."""
        score, label, color = calculate_password_strength("LongPasswordWithoutDigits!")
        # Missing digit fails mandatory policy
        self.assertNotIn(label, ["Good", "Strong"])
        self.assertEqual(label, "Fair")
        self.assertEqual(color, "#F59E0B")
        self.assertTrue(0 <= score <= 100)

    def test_valid_password_meeting_minimum_policy(self) -> None:
        """Verify valid password meeting minimum policy is classified as Good."""
        score, label, color = calculate_password_strength("ValidPass1!")
        self.assertEqual(label, "Good")
        self.assertEqual(color, "#2563EB")
        self.assertTrue(65 <= score < 85)

    def test_valid_password_classified_as_strong(self) -> None:
        """Verify long, highly diverse password achieves Strong label and green color."""
        score, label, color = calculate_password_strength("Super#Strong&Password2026!")
        self.assertGreaterEqual(score, 85)
        self.assertEqual(label, "Strong")
        self.assertEqual(color, "#16A34A")

    def test_score_bounded_between_0_and_100(self) -> None:
        """Verify strength score never exceeds 100 or drops below 0."""
        passwords = ["", "a", "123", "A" * 50, "P@ssw0rd!#$%" * 5]
        for pwd in passwords:
            score, _, _ = calculate_password_strength(pwd)
            self.assertTrue(0 <= score <= 100, f"Score {score} out of bounds for '{pwd}'")


if __name__ == "__main__":
    unittest.main()
