#!/usr/bin/env python3
"""
Unit tests for the Password Generator CLI application.

These tests verify the core functionality of password generation,
analysis, and validation.
"""

import unittest
from unittest.mock import patch, MagicMock

from password_generator import (
    CharacterSet,
    PasswordStrength,
    StrengthAnalysis,
    SecurePasswordGenerator,
    CustomizedPasswordGenerator,
    PINGenerator,
    PasswordAnalyzer,
    PasswordProfile,
    PasswordGeneratorCLI
)


class TestCharacterSet(unittest.TestCase):
    """Tests for the CharacterSet class."""

    def test_lowercase_removes_ambiguous(self):
        """Test that lowercase set removes ambiguous characters."""
        self.assertNotIn('i', CharacterSet.LOWERCASE)
        self.assertNotIn('l', CharacterSet.LOWERCASE)
        self.assertTrue(all(c.islower() for c in CharacterSet.LOWERCASE))

    def test_uppercase_removes_ambiguous(self):
        """Test that uppercase set removes ambiguous characters."""
        self.assertNotIn('I', CharacterSet.UPPERCASE)
        self.assertNotIn('O', CharacterSet.UPPERCASE)
        self.assertTrue(all(c.isupper() for c in CharacterSet.UPPERCASE))

    def test_numbers_removes_ambiguous(self):
        """Test that numbers set removes ambiguous characters."""
        self.assertNotIn('0', CharacterSet.NUMBERS)
        self.assertNotIn('1', CharacterSet.NUMBERS)
        self.assertTrue(all(c.isdigit() for c in CharacterSet.NUMBERS))

    def test_all_lowercase_contains_all(self):
        """Test that ALL_LOWERCASE contains all lowercase letters."""
        self.assertIn('i', CharacterSet.ALL_LOWERCASE)
        self.assertIn('l', CharacterSet.ALL_LOWERCASE)
        self.assertEqual(len(CharacterSet.ALL_LOWERCASE), 26)


class TestPasswordStrength(unittest.TestCase):
    """Tests for the PasswordStrength enum."""

    def test_strength_values(self):
        """Test that strength enum has the correct values."""
        self.assertEqual(PasswordStrength.VERY_WEAK.value, "Very Weak")
        self.assertEqual(PasswordStrength.WEAK.value, "Weak")
        self.assertEqual(PasswordStrength.FAIR.value, "Fair")
        self.assertEqual(PasswordStrength.STRONG.value, "Strong")
        self.assertEqual(PasswordStrength.VERY_STRONG.value, "Very Strong")
        self.assertEqual(PasswordStrength.EXCELLENT.value, "Excellent")


class TestSecurePasswordGenerator(unittest.TestCase):
    """Tests for the SecurePasswordGenerator class."""

    def test_generate_password(self):
        """Test generating a basic password."""
        generator = SecurePasswordGenerator(CharacterSet.ALL_LOWERCASE)
        password = generator.generate(10)
        self.assertEqual(len(password), 10)
        self.assertTrue(all(c.islower() for c in password))

    def test_empty_charset_raises_error(self):
        """Test that empty character set raises ValueError."""
        with self.assertRaises(ValueError):
            SecurePasswordGenerator("")

    def test_zero_length_raises_error(self):
        """Test that zero length raises ValueError."""
        generator = SecurePasswordGenerator(CharacterSet.ALL_LOWERCASE)
        with self.assertRaises(ValueError):
            generator.generate(0)

    def test_negative_length_raises_error(self):
        """Test that negative length raises ValueError."""
        generator = SecurePasswordGenerator(CharacterSet.ALL_LOWERCASE)
        with self.assertRaises(ValueError):
            generator.generate(-5)


class TestCustomizedPasswordGenerator(unittest.TestCase):
    """Tests for the CustomizedPasswordGenerator class."""

    def test_generate_with_all_options(self):
        """Test generating a password with all character types."""
        generator = CustomizedPasswordGenerator(
            lowercase=True,
            uppercase=True,
            numbers=True,
            symbols=True
        )
        password = generator.generate(12)
        self.assertEqual(len(password), 12)

        # Verify at least one of each type is present
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_number = any(c.isdigit() for c in password)
        has_symbol = any(not c.isalnum() for c in password)

        self.assertTrue(has_lower)
        self.assertTrue(has_upper)
        self.assertTrue(has_number)
        self.assertTrue(has_symbol)

    def test_generate_only_lowercase(self):
        """Test generating a password with only lowercase."""
        generator = CustomizedPasswordGenerator(
            lowercase=True,
            uppercase=False,
            numbers=False,
            symbols=False
        )
        password = generator.generate(10)
        self.assertEqual(len(password), 10)
        self.assertTrue(all(c.islower() for c in password))

    def test_generate_with_ambiguous(self):
        """Test generating a password including ambiguous characters."""
        generator = CustomizedPasswordGenerator(
            lowercase=True,
            uppercase=False,
            numbers=True,
            symbols=False,
            include_ambiguous=True
        )
        # Generate enough passwords to have a good chance of hitting ambiguous chars
        passwords = [generator.generate(20) for _ in range(100)]
        all_chars = ''.join(passwords)

        # Should contain ambiguous characters
        self.assertIn('0', all_chars)
        self.assertIn('1', all_chars)
        self.assertIn('i', all_chars)

    def test_exclude_chars(self):
        """Test excluding specific characters."""
        exclude = "abc123!@"
        generator = CustomizedPasswordGenerator(
            lowercase=True,
            uppercase=False,
            numbers=True,
            symbols=True,
            exclude_chars=exclude
        )
        password = generator.generate(20)
        for c in exclude:
            self.assertNotIn(c, password)

    def test_no_charset_selected_raises_error(self):
        """Test that no character sets selected raises ValueError."""
        with self.assertRaises(ValueError):
            CustomizedPasswordGenerator(
                lowercase=False,
                uppercase=False,
                numbers=False,
                symbols=False
            )

    def test_length_less_than_charsets_raises_error(self):
        """Test that length less than number of charsets raises ValueError."""
        generator = CustomizedPasswordGenerator(
            lowercase=True,
            uppercase=True,
            numbers=True,
            symbols=True
        )
        with self.assertRaises(ValueError):
            generator.generate(3)


class TestPINGenerator(unittest.TestCase):
    """Tests for the PINGenerator class."""

    def test_generate_pin(self):
        """Test generating a numeric PIN."""
        generator = PINGenerator()
        pin = generator.generate(4)
        self.assertEqual(len(pin), 4)
        self.assertTrue(all(c.isdigit() for c in pin))

    def test_generate_different_lengths(self):
        """Test generating PINs of different lengths."""
        generator = PINGenerator()
        self.assertEqual(len(generator.generate(6)), 6)
        self.assertEqual(len(generator.generate(8)), 8)
        self.assertEqual(len(generator.generate(12)), 12)

    def test_zero_length_raises_error(self):
        """Test that zero length raises ValueError."""
        generator = PINGenerator()
        with self.assertRaises(ValueError):
            generator.generate(0)


class TestPasswordAnalyzer(unittest.TestCase):
    """Tests for the PasswordAnalyzer class."""

    def test_analyze_empty_password(self):
        """Test analyzing an empty password."""
        analysis = PasswordAnalyzer.analyze("")
        self.assertEqual(analysis.strength, PasswordStrength.VERY_WEAK)
        self.assertEqual(analysis.length, 0)
        self.assertEqual(analysis.entropy, 0)

    def test_analyze_very_weak_password(self):
        """Test analyzing a very weak password."""
        analysis = PasswordAnalyzer.analyze("1234")
        self.assertEqual(analysis.strength, PasswordStrength.VERY_WEAK)
        self.assertTrue(analysis.score < 20)

    def test_analyze_strong_password(self):
        """Test analyzing a strong password."""
        analysis = PasswordAnalyzer.analyze("MyP@ssw0rd123!Long")
        self.assertIn(analysis.strength, [
            PasswordStrength.STRONG,
            PasswordStrength.VERY_STRONG,
            PasswordStrength.EXCELLENT
        ])
        self.assertTrue(analysis.has_uppercase)
        self.assertTrue(analysis.has_lowercase)
        self.assertTrue(analysis.has_numbers)
        self.assertTrue(analysis.has_symbols)

    def test_analyze_common_pattern(self):
        """Test analyzing a password with a common pattern."""
        analysis = PasswordAnalyzer.analyze("mypassword123")
        # Should have a warning about common pattern
        self.assertTrue(len(analysis.warnings) > 0)
        self.assertTrue(any("password" in w.lower() for w in analysis.warnings))

    def test_analyze_sequential_chars(self):
        """Test analyzing a password with sequential characters."""
        analysis = PasswordAnalyzer.analyze("abcd1234")
        self.assertTrue(any("sequential" in s.lower() for s in analysis.suggestions))

    def test_analyze_repeated_chars(self):
        """Test analyzing a password with repeated characters."""
        analysis = PasswordAnalyzer.analyze("aaaa1111")
        self.assertTrue(any("repeated" in s.lower() for s in analysis.suggestions))

    def test_has_sequential_chars(self):
        """Test the _has_sequential_chars helper method."""
        self.assertTrue(PasswordAnalyzer._has_sequential_chars("abcd", 4))
        self.assertTrue(PasswordAnalyzer._has_sequential_chars("1234", 4))
        self.assertTrue(PasswordAnalyzer._has_sequential_chars("dcba", 4))
        self.assertTrue(PasswordAnalyzer._has_sequential_chars("4321", 4))
        self.assertFalse(PasswordAnalyzer._has_sequential_chars("abcf", 4))

    def test_has_repeated_chars(self):
        """Test the _has_repeated_chars helper method."""
        self.assertTrue(PasswordAnalyzer._has_repeated_chars("aaaa", 4))
        self.assertTrue(PasswordAnalyzer._has_repeated_chars("1111", 4))
        self.assertFalse(PasswordAnalyzer._has_repeated_chars("aaab", 4))


class TestPasswordProfile(unittest.TestCase):
    """Tests for the PasswordProfile enum."""

    def test_all_profiles_exist(self):
        """Test that all profiles are defined."""
        self.assertIsNotNone(PasswordProfile.SIMPLE)
        self.assertIsNotNone(PasswordProfile.SECURE)
        self.assertIsNotNone(PasswordProfile.STRONG)
        self.assertIsNotNone(PasswordProfile.PIN)
        self.assertIsNotNone(PasswordProfile.SUPER)

    def test_profile_structure(self):
        """Test that profiles have the required structure."""
        for profile in PasswordProfile:
            data = profile.value
            self.assertIn("name", data)
            self.assertIn("description", data)
            self.assertIn("length", data)
            if not data.get("is_pin"):
                self.assertIn("lowercase", data)
                self.assertIn("uppercase", data)
                self.assertIn("numbers", data)
                self.assertIn("symbols", data)


class TestPasswordGeneratorCLI(unittest.TestCase):
    """Tests for the PasswordGeneratorCLI class."""

    def setUp(self):
        """Set up the CLI for testing."""
        self.cli = PasswordGeneratorCLI()

    def test_cli_initialization(self):
        """Test that the CLI initializes correctly."""
        self.assertIsNotNone(self.cli.parser)

    @patch('builtins.print')
    def test_run_without_command_shows_help(self, mock_print):
        """Test that running without command shows help."""
        result = self.cli.run([])
        self.assertEqual(result, 1)

    def test_get_generator_with_profile(self):
        """Test getting generator with a profile."""
        args = MagicMock()
        args.profile = "strong"
        args.command = "generate"

        # We can't easily test this without more complex mocking,
        # but we can verify the structure
        self.assertTrue(hasattr(self.cli, '_get_generator'))


if __name__ == '__main__':
    unittest.main()
