#!/usr/bin/env python3
"""
Password Generator CLI - A secure and versatile password generation tool.

This CLI application generates strong, random passwords with customizable
complexity and length options. It also includes password strength analysis
and validation features.

Features:
- Generate passwords of any length
- Customizable character sets (uppercase, lowercase, numbers, symbols)
- Exclude specific characters
- Copy to clipboard support
- Password strength checker
- Generate multiple passwords at once
- Preset profiles (secure, strong, simple)
- PIN number generation

Usage:
    python password_generator.py generate
    python password_generator.py generate --length 20 --uppercase --numbers --symbols
    python password_generator.py check "MyPassword123!"
    python password_generator.py batch 5
"""

import argparse
import random
import secrets
import string
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Set, Tuple
from math import log2


class CharacterSet:
    """
    Collections of character sets for password generation.

    Each character set is carefully curated to avoid ambiguous characters
    that can be confused with one another (like 'l', '1', 'I', or 'O', '0').
    """

    LOWERCASE = "abcdefghjkmnpqrstuvwxyz"  # Removed 'l' and 'i' for clarity
    UPPERCASE = "ABCDEFGHJKMNPQRSTUVWXYZ"  # Removed 'I' and 'O' for clarity
    NUMBERS = "23456789"  # Removed '0' and '1' for clarity
    SYMBOLS = "!@#$%^&*_+-=?/~"  # Common symbols that are easy to type
    AMBIGUOUS_LOWERCASE = "il"
    AMBIGUOUS_UPPERCASE = "IO"
    AMBIGUOUS_NUMBERS = "01"
    ALL_LOWERCASE = string.ascii_lowercase
    ALL_UPPERCASE = string.ascii_uppercase
    ALL_NUMBERS = string.digits
    ALL_SYMBOLS = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"


class PasswordStrength(Enum):
    """Password strength classification levels."""
    VERY_WEAK = "Very Weak"
    WEAK = "Weak"
    FAIR = "Fair"
    STRONG = "Strong"
    VERY_STRONG = "Very Strong"
    EXCELLENT = "Excellent"


@dataclass
class StrengthAnalysis:
    """Result of a password strength analysis."""
    strength: PasswordStrength
    score: int  # 0-100
    entropy: float  # bits of entropy
    suggestions: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    has_uppercase: bool = False
    has_lowercase: bool = False
    has_numbers: bool = False
    has_symbols: bool = False
    length: int = 0


class PasswordGeneratorStrategy(ABC):
    """Abstract base class for password generation strategies."""

    @abstractmethod
    def generate(self, length: int) -> str:
        """
        Generate a password of the specified length.

        Args:
            length: The desired length of the password.

        Returns:
            A generated password string.
        """
        pass


class SecurePasswordGenerator(PasswordGeneratorStrategy):
    """
    Cryptographically secure password generator using secrets module.

    This strategy provides maximum security by using the secrets module
    which is designed for generating cryptographically strong random numbers.
    """

    def __init__(self, charset: str):
        """
        Initialize the secure password generator.

        Args:
            charset: The character set to use for generating passwords.
        """
        if not charset:
            raise ValueError("Character set cannot be empty")
        self.charset = charset

    def generate(self, length: int) -> str:
        """Generate a cryptographically secure password."""
        if length <= 0:
            raise ValueError("Password length must be positive")
        return ''.join(secrets.choice(self.charset) for _ in range(length))


class CustomizedPasswordGenerator(PasswordGeneratorStrategy):
    """
    Password generator that ensures specific character types are included.

    This strategy guarantees that the generated password contains at least
    one character from each selected character set.
    """

    def __init__(
        self,
        lowercase: bool = True,
        uppercase: bool = False,
        numbers: bool = False,
        symbols: bool = False,
        include_ambiguous: bool = False,
        exclude_chars: str = ""
    ):
        """
        Initialize the customized password generator.

        Args:
            lowercase: Include lowercase letters.
            uppercase: Include uppercase letters.
            numbers: Include numbers.
            symbols: Include symbols.
            include_ambiguous: Include ambiguous characters like 'l', '1', 'I', 'O', '0'.
            exclude_chars: Additional characters to exclude.
        """
        self.sets: List[str] = []
        self.charset = ""
        self.exclude_chars = set(exclude_chars)

        if include_ambiguous:
            if lowercase:
                self._add_chars(CharacterSet.ALL_LOWERCASE)
            if uppercase:
                self._add_chars(CharacterSet.ALL_UPPERCASE)
            if numbers:
                self._add_chars(CharacterSet.ALL_NUMBERS)
        else:
            if lowercase:
                self._add_chars(CharacterSet.LOWERCASE)
            if uppercase:
                self._add_chars(CharacterSet.UPPERCASE)
            if numbers:
                self._add_chars(CharacterSet.NUMBERS)

        if symbols:
            self._add_chars(CharacterSet.SYMBOLS)

        if not self.charset:
            raise ValueError("At least one character set must be selected")

    def _add_chars(self, chars: str) -> None:
        """Add characters to the character set, applying exclusions."""
        filtered_chars = ''.join(c for c in chars if c not in self.exclude_chars)
        if filtered_chars:
            self.sets.append(filtered_chars)
            self.charset += filtered_chars

    def generate(self, length: int) -> str:
        """
        Generate a password that includes at least one character from each set.

        Args:
            length: The desired length of the password.

        Returns:
            A generated password string.

        Raises:
            ValueError: If length is less than the number of required character sets.
        """
        if length < len(self.sets):
            raise ValueError(
                f"Password length must be at least {len(self.sets)} "
                f"to include all required character types"
            )

        password: List[str] = []

        # Ensure at least one character from each set
        for char_set in self.sets:
            password.append(secrets.choice(char_set))

        # Fill the rest with random characters from all sets
        for _ in range(length - len(self.sets)):
            password.append(secrets.choice(self.charset))

        # Shuffle the password
        random.shuffle(password)
        return ''.join(password)


class PINGenerator(PasswordGeneratorStrategy):
    """
    PIN number generator for numeric passwords.
    """

    def generate(self, length: int) -> str:
        """Generate a numeric PIN."""
        if length <= 0:
            raise ValueError("PIN length must be positive")
        return ''.join(secrets.choice(string.digits) for _ in range(length))


class PasswordAnalyzer:
    """
    Analyzes password strength and provides security recommendations.
    """

    # Common password patterns and words to check against
    COMMON_PATTERNS = [
        "123456", "password", "qwerty", "abc123", "monkey",
        "1234567", "letmein", "trustno1", "dragon", "12345",
        "baseball", "iloveyou", "master", "sunshine", "ashley",
        "bailey", "passw0rd", "shadow", "123123", "654321"
    ]

    @classmethod
    def analyze(cls, password: str) -> StrengthAnalysis:
        """
        Analyze a password and return a comprehensive strength assessment.

        Args:
            password: The password to analyze.

        Returns:
            A StrengthAnalysis object with the assessment results.
        """
        analysis = StrengthAnalysis(
            strength=PasswordStrength.VERY_WEAK,
            score=0,
            entropy=0.0,
            length=len(password)
        )

        # Check character types
        analysis.has_lowercase = any(c.islower() for c in password)
        analysis.has_uppercase = any(c.isupper() for c in password)
        analysis.has_numbers = any(c.isdigit() for c in password)
        analysis.has_symbols = any(not c.isalnum() for c in password)

        # Calculate character set size for entropy
        charset_size = 0
        if analysis.has_lowercase:
            charset_size += 26
        if analysis.has_uppercase:
            charset_size += 26
        if analysis.has_numbers:
            charset_size += 10
        if analysis.has_symbols:
            charset_size += 33  # Approximate for common symbols

        # Calculate entropy (bits)
        if charset_size > 0 and len(password) > 0:
            analysis.entropy = len(password) * log2(charset_size)
        else:
            analysis.entropy = 0

        # Base score from entropy
        analysis.score = min(100, int(analysis.entropy / 2))

        # Apply bonuses and penalties
        score = analysis.score

        # Length bonuses
        if len(password) >= 8:
            score += 5
        if len(password) >= 12:
            score += 10
        if len(password) >= 16:
            score += 10
        if len(password) >= 20:
            score += 10

        # Character type bonuses
        types_count = sum([
            analysis.has_lowercase,
            analysis.has_uppercase,
            analysis.has_numbers,
            analysis.has_symbols
        ])

        if types_count >= 2:
            score += 10
        if types_count >= 3:
            score += 15
        if types_count >= 4:
            score += 20

        # Warnings and suggestions
        if len(password) < 8:
            analysis.warnings.append("Password is too short (minimum 8 characters recommended)")
            score = max(0, score - 20)

        if not analysis.has_lowercase and not analysis.has_uppercase:
            analysis.warnings.append("Password should contain letters")
            score = max(0, score - 10)

        if not analysis.has_numbers:
            analysis.suggestions.append("Consider adding numbers for extra security")

        if not analysis.has_symbols and len(password) < 16:
            analysis.suggestions.append("Consider adding symbols for extra security")

        # Check for common patterns
        lower_password = password.lower()
        for pattern in cls.COMMON_PATTERNS:
            if pattern in lower_password:
                analysis.warnings.append(f"Password contains a common pattern: '{pattern}'")
                score = max(0, score - 30)
                break

        # Check for sequential characters
        if cls._has_sequential_chars(password, 4):
            analysis.suggestions.append("Avoid sequential characters (e.g., 1234, abcd)")
            score = max(0, score - 10)

        # Check for repeated characters
        if cls._has_repeated_chars(password, 4):
            analysis.suggestions.append("Avoid repeated characters (e.g., aaaa, 1111)")
            score = max(0, score - 10)

        analysis.score = min(100, max(0, score))

        # Determine strength level
        if analysis.score >= 90:
            analysis.strength = PasswordStrength.EXCELLENT
        elif analysis.score >= 75:
            analysis.strength = PasswordStrength.VERY_STRONG
        elif analysis.score >= 60:
            analysis.strength = PasswordStrength.STRONG
        elif analysis.score >= 40:
            analysis.strength = PasswordStrength.FAIR
        elif analysis.score >= 20:
            analysis.strength = PasswordStrength.WEAK
        else:
            analysis.strength = PasswordStrength.VERY_WEAK

        return analysis

    @staticmethod
    def _has_sequential_chars(password: str, length: int) -> bool:
        """Check if password contains sequential characters of specified length."""
        if len(password) < length:
            return False

        for i in range(len(password) - length + 1):
            window = password[i:i + length]

            # Check ascending
            ascending = True
            for j in range(1, length):
                if ord(window[j]) != ord(window[j - 1]) + 1:
                    ascending = False
                    break
            if ascending:
                return True

            # Check descending
            descending = True
            for j in range(1, length):
                if ord(window[j]) != ord(window[j - 1]) - 1:
                    descending = False
                    break
            if descending:
                return True

        return False

    @staticmethod
    def _has_repeated_chars(password: str, length: int) -> bool:
        """Check if password contains repeated characters of specified length."""
        if len(password) < length:
            return False

        for i in range(len(password) - length + 1):
            window = password[i:i + length]
            if all(c == window[0] for c in window):
                return True
        return False


class PasswordProfile(Enum):
    """
    Pre-configured password generation profiles.
    """
    SIMPLE = {
        "name": "simple",
        "description": "Simple password for non-sensitive use",
        "length": 8,
        "lowercase": True,
        "uppercase": False,
        "numbers": True,
        "symbols": False
    }
    SECURE = {
        "name": "secure",
        "description": "Secure password for general use",
        "length": 12,
        "lowercase": True,
        "uppercase": True,
        "numbers": True,
        "symbols": False
    }
    STRONG = {
        "name": "strong",
        "description": "Strong password for sensitive accounts",
        "length": 16,
        "lowercase": True,
        "uppercase": True,
        "numbers": True,
        "symbols": True
    }
    PIN = {
        "name": "pin",
        "description": "Numeric PIN for quick access",
        "length": 4,
        "is_pin": True
    }
    SUPER = {
        "name": "super",
        "description": "Maximum security password",
        "length": 32,
        "lowercase": True,
        "uppercase": True,
        "numbers": True,
        "symbols": True
    }


class PasswordGeneratorCLI:
    """
    Command-line interface for the Password Generator application.
    """

    def __init__(self):
        """Initialize the CLI."""
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser."""
        parser = argparse.ArgumentParser(
            description="Password Generator CLI - Generate secure, random passwords",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s generate
  %(prog)s generate --length 20 --uppercase --numbers --symbols
  %(prog)s generate --profile strong
  %(prog)s check "MyPassword123!"
  %(prog)s batch 5 --length 16
  %(prog)s pin 6
            """
        )

        subparsers = parser.add_subparsers(title="Commands", dest="command")

        # Generate command
        generate_parser = subparsers.add_parser("generate", help="Generate a password")
        generate_parser.add_argument(
            "--length", "-l",
            type=int,
            default=12,
            help="Password length (default: 12)"
        )
        generate_parser.add_argument(
            "--uppercase", "-u",
            action="store_true",
            help="Include uppercase letters"
        )
        generate_parser.add_argument(
            "--lowercase", "-L",
            action="store_true",
            help="Include lowercase letters (default: True)"
        )
        generate_parser.add_argument(
            "--no-lowercase",
            action="store_true",
            help="Exclude lowercase letters"
        )
        generate_parser.add_argument(
            "--numbers", "-n",
            action="store_true",
            help="Include numbers"
        )
        generate_parser.add_argument(
            "--symbols", "-s",
            action="store_true",
            help="Include symbols"
        )
        generate_parser.add_argument(
            "--ambiguous", "-a",
            action="store_true",
            help="Include ambiguous characters (l, 1, I, O, 0)"
        )
        generate_parser.add_argument(
            "--exclude", "-x",
            default="",
            help="Exclude specific characters"
        )
        generate_parser.add_argument(
            "--profile", "-p",
            choices=["simple", "secure", "strong", "pin", "super"],
            help="Use a preset profile"
        )
        generate_parser.add_argument(
            "--copy", "-c",
            action="store_true",
            help="Copy password to clipboard"
        )
        generate_parser.add_argument(
            "--no-analyze",
            action="store_true",
            help="Skip strength analysis"
        )

        # Check command
        check_parser = subparsers.add_parser("check", help="Check password strength")
        check_parser.add_argument("password", help="Password to analyze")

        # Batch command
        batch_parser = subparsers.add_parser("batch", help="Generate multiple passwords")
        batch_parser.add_argument("count", type=int, help="Number of passwords to generate")
        batch_parser.add_argument(
            "--length", "-l",
            type=int,
            default=12,
            help="Password length (default: 12)"
        )
        batch_parser.add_argument(
            "--uppercase", "-u",
            action="store_true",
            help="Include uppercase letters"
        )
        batch_parser.add_argument(
            "--numbers", "-n",
            action="store_true",
            help="Include numbers"
        )
        batch_parser.add_argument(
            "--symbols", "-s",
            action="store_true",
            help="Include symbols"
        )
        batch_parser.add_argument(
            "--profile", "-p",
            choices=["simple", "secure", "strong", "pin", "super"],
            help="Use a preset profile"
        )

        # PIN command
        pin_parser = subparsers.add_parser("pin", help="Generate a numeric PIN")
        pin_parser.add_argument(
            "length",
            type=int,
            nargs="?",
            default=4,
            help="PIN length (default: 4)"
        )
        pin_parser.add_argument(
            "--copy", "-c",
            action="store_true",
            help="Copy PIN to clipboard"
        )

        # List profiles command
        subparsers.add_parser("profiles", help="List available profiles")

        return parser

    def _copy_to_clipboard(self, text: str) -> bool:
        """
        Copy text to clipboard.

        Args:
            text: The text to copy.

        Returns:
            True if successful, False otherwise.
        """
        try:
            import subprocess
            import platform

            system = platform.system()

            if system == "Darwin":  # macOS
                subprocess.run(
                    ["pbcopy"],
                    input=text.encode("utf-8"),
                    check=True
                )
            elif system == "Linux":
                try:
                    subprocess.run(
                        ["xclip", "-selection", "clipboard"],
                        input=text.encode("utf-8"),
                        check=True
                    )
                except FileNotFoundError:
                    try:
                        subprocess.run(
                            ["wl-copy"],
                            input=text.encode("utf-8"),
                            check=True
                        )
                    except FileNotFoundError:
                        print("Warning: Could not copy to clipboard (neither xclip nor wl-copy available)", file=sys.stderr)
                        return False
            elif system == "Windows":
                subprocess.run(
                    ["clip"],
                    input=text.encode("utf-16le"),
                    check=True
                )
            else:
                print(f"Warning: Clipboard not supported on {system}", file=sys.stderr)
                return False

            return True
        except Exception as e:
            print(f"Warning: Could not copy to clipboard: {e}", file=sys.stderr)
            return False

    def _print_strength_analysis(self, analysis: StrengthAnalysis) -> None:
        """
        Print a formatted strength analysis.

        Args:
            analysis: The strength analysis to display.
        """
        # Color codes
        colors = {
            PasswordStrength.VERY_WEAK: "\033[91m",  # Red
            PasswordStrength.WEAK: "\033[91m",        # Red
            PasswordStrength.FAIR: "\033[93m",        # Yellow
            PasswordStrength.STRONG: "\033[92m",      # Green
            PasswordStrength.VERY_STRONG: "\033[92m", # Green
            PasswordStrength.EXCELLENT: "\033[96m"    # Cyan
        }
        reset = "\033[0m"

        print(f"\nStrength: {colors[analysis.strength]}{analysis.strength.value}{reset}")
        print(f"Score: {analysis.score}/100")
        print(f"Entropy: {analysis.entropy:.1f} bits")

        print("\nCharacter types:")
        types = [
            ("Uppercase letters", analysis.has_uppercase),
            ("Lowercase letters", analysis.has_lowercase),
            ("Numbers", analysis.has_numbers),
            ("Symbols", analysis.has_symbols)
        ]
        for name, present in types:
            status = "✓" if present else "✗"
            print(f"  {status} {name}")

        if analysis.warnings:
            print(f"\n{colors[PasswordStrength.WEAK]}Warnings:{reset}")
            for warning in analysis.warnings:
                print(f"  ⚠ {warning}")

        if analysis.suggestions:
            print(f"\n{colors[PasswordStrength.FAIR]}Suggestions:{reset}")
            for suggestion in analysis.suggestions:
                print(f"  💡 {suggestion}")

        print()

    def _get_generator(self, args) -> Tuple[PasswordGeneratorStrategy, int]:
        """
        Get the appropriate password generator based on arguments.

        Args:
            args: Parsed command-line arguments.

        Returns:
            Tuple of (generator, length).
        """
        # Apply profile if specified
        if hasattr(args, 'profile') and args.profile:
            profile = PasswordProfile[args.profile.upper()].value

            if profile.get("is_pin"):
                return PINGenerator(), profile["length"]

            return CustomizedPasswordGenerator(
                lowercase=profile.get("lowercase", True),
                uppercase=profile.get("uppercase", False),
                numbers=profile.get("numbers", False),
                symbols=profile.get("symbols", False)
            ), profile["length"]

        # Determine settings
        length = args.length
        lowercase = not args.no_lowercase if hasattr(args, 'no_lowercase') else True
        if hasattr(args, 'lowercase') and args.lowercase:
            lowercase = True

        # Check if we're generating a PIN
        if args.command == "pin":
            return PINGenerator(), args.length

        ambiguous = args.ambiguous if hasattr(args, 'ambiguous') else False
        exclude = args.exclude if hasattr(args, 'exclude') else ""

        # Create generator
        generator = CustomizedPasswordGenerator(
            lowercase=lowercase,
            uppercase=args.uppercase,
            numbers=args.numbers,
            symbols=args.symbols if hasattr(args, 'symbols') else False,
            include_ambiguous=ambiguous,
            exclude_chars=exclude
        )

        return generator, length

    def run(self, args: Optional[List[str]] = None) -> int:
        """
        Run the CLI with the given arguments.

        Args:
            args: Command-line arguments. If None, uses sys.argv[1:].

        Returns:
            Exit code (0 for success, 1 for error).
        """
        parsed_args = self.parser.parse_args(args)

        if not parsed_args.command:
            self.parser.print_help()
            return 1

        try:
            if parsed_args.command == "generate":
                generator, length = self._get_generator(parsed_args)
                password = generator.generate(length)
                print("Generated Password:")
                print(password)

                if hasattr(parsed_args, 'copy') and parsed_args.copy:
                    if self._copy_to_clipboard(password):
                        print("Copied to clipboard!")

                if not parsed_args.no_analyze:
                    analysis = PasswordAnalyzer.analyze(password)
                    self._print_strength_analysis(analysis)

                return 0

            elif parsed_args.command == "check":
                analysis = PasswordAnalyzer.analyze(parsed_args.password)
                print("Password Analysis:")
                self._print_strength_analysis(analysis)
                return 0

            elif parsed_args.command == "batch":
                generator, length = self._get_generator(parsed_args)

                print(f"Generating {parsed_args.count} passwords:")
                print("-" * 60)

                for i in range(parsed_args.count):
                    password = generator.generate(length)
                    print(f"{i + 1:2d}. {password}")

                print("-" * 60)
                return 0

            elif parsed_args.command == "pin":
                generator, length = self._get_generator(parsed_args)
                pin = generator.generate(length)
                print("Generated PIN:")
                print(pin)

                if parsed_args.copy:
                    if self._copy_to_clipboard(pin):
                        print("Copied to clipboard!")

                return 0

            elif parsed_args.command == "profiles":
                print("Available Profiles:")
                print("-" * 60)
                for profile in PasswordProfile:
                    data = profile.value
                    print(f"{data['name']:10s} - {data['description']}")
                    if not data.get('is_pin'):
                        print(f"           Length: {data['length']}, "
                              f"Lower: {data['lowercase']}, "
                              f"Upper: {data['uppercase']}, "
                              f"Numbers: {data['numbers']}, "
                              f"Symbols: {data['symbols']}")
                    else:
                        print(f"           Length: {data['length']} (PIN only)")
                    print()
                return 0

            else:
                print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
                return 1

        except KeyboardInterrupt:
            print("\nOperation cancelled by user", file=sys.stderr)
            return 130
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        except Exception as e:
            print(f"Unexpected error: {e}", file=sys.stderr)
            return 1


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code.
    """
    cli = PasswordGeneratorCLI()
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
