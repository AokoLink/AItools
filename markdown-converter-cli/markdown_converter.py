#!/usr/bin/env python3
"""
Markdown Converter CLI - A command-line Markdown to HTML converter.

This CLI tool converts Markdown files to HTML with various options.

Usage:
    python markdown_converter.py convert input.md
    python markdown_converter.py convert input.md -o output.html
    python markdown_converter.py convert --dir ./docs --outdir ./html
"""

import argparse
import os
import sys
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Callable


class HeadingLevel(Enum):
    """Markdown heading levels."""
    H1 = 1
    H2 = 2
    H3 = 3
    H4 = 4
    H5 = 5
    H6 = 6


@dataclass
class MarkdownDocument:
    """Represents a Markdown document."""
    source: str
    content: str
    metadata: Dict[str, str] = None


class MarkdownConverter:
    """Converts Markdown to HTML."""

    def __init__(self):
        self._rules: List[Tuple[re.Pattern, Callable]] = [
            (re.compile(r'^# (.*)$', re.MULTILINE), self._convert_h1),
            (re.compile(r'^## (.*)$', re.MULTILINE), self._convert_h2),
            (re.compile(r'^### (.*)$', re.MULTILINE), self._convert_h3),
            (re.compile(r'^#### (.*)$', re.MULTILINE), self._convert_h4),
            (re.compile(r'^##### (.*)$', re.MULTILINE), self._convert_h5),
            (re.compile(r'^###### (.*)$', re.MULTILINE), self._convert_h6),
            (re.compile(r'\*\*(.*?)\*\*', re.DOTALL), self._convert_bold),
            (re.compile(r'\*(.*?)\*', re.DOTALL), self._convert_italic),
            (re.compile(r'\[(.*?)\]\((.*?)\)', re.DOTALL), self._convert_link),
            (re.compile(r'!\[(.*?)\]\((.*?)\)', re.DOTALL), self._convert_image),
            (re.compile(r'`(.*?)`', re.DOTALL), self._convert_code),
            (re.compile(r'^```([\w]*)$(.*?)^```$', re.MULTILINE | re.DOTALL), self._convert_code_block),
            (re.compile(r'^\* (.*)$', re.MULTILINE), self._convert_list_item),
            (re.compile(r'^\- (.*)$', re.MULTILINE), self._convert_list_item),
            (re.compile(r'^\d+\. (.*)$', re.MULTILINE), self._convert_ordered_list_item),
            (re.compile(r'^\s*(?:\*|\+|\-) \s*$', re.MULTILINE), self._convert_empty_list_item),
            (re.compile(r'^> (.*)$', re.MULTILINE), self._convert_blockquote),
            (re.compile(r'---', re.MULTILINE), self._convert_horizontal_rule),
            (re.compile(r'^\s*$', re.MULTILINE), self._convert_paragraph),
        ]

    @staticmethod
    def _convert_h1(match):
        return f"<h1>{match.group(1)}</h1>"

    @staticmethod
    def _convert_h2(match):
        return f"<h2>{match.group(1)}</h2>"

    @staticmethod
    def _convert_h3(match):
        return f"<h3>{match.group(1)}</h3>"

    @staticmethod
    def _convert_h4(match):
        return f"<h4>{match.group(1)}</h4>"

    @staticmethod
    def _convert_h5(match):
        return f"<h5>{match.group(1)}</h5>"

    @staticmethod
    def _convert_h6(match):
        return f"<h6>{match.group(1)}</h6>"

    @staticmethod
    def _convert_bold(match):
        return f"<strong>{match.group(1)}</strong>"

    @staticmethod
    def _convert_italic(match):
        return f"<em>{match.group(1)}</em>"

    @staticmethod
    def _convert_link(match):
        text, href = match.group(1), match.group(2)
        return f'<a href="{href}">{text}</a>'

    @staticmethod
    def _convert_image(match):
        alt, src = match.group(1), match.group(2)
        return f'<img src="{src}" alt="{alt}" />'

    @staticmethod
    def _convert_code(match):
        return f"<code>{match.group(1)}</code>"

    @staticmethod
    def _convert_code_block(match):
        lang, code = match.group(1), match.group(2)
        if lang:
            return f'<pre><code class="language-{lang}">{code}</code></pre>'
        else:
            return f"<pre><code>{code}</code></pre>"

    @staticmethod
    def _convert_list_item(match):
        return f"<li>{match.group(1)}</li>"

    @staticmethod
    def _convert_ordered_list_item(match):
        return f"<li>{match.group(1)}</li>"

    @staticmethod
    def _convert_empty_list_item(match):
        return ""

    @staticmethod
    def _convert_blockquote(match):
        return f"<blockquote>{match.group(1)}</blockquote>"

    @staticmethod
    def _convert_horizontal_rule(match):
        return "<hr>"

    @staticmethod
    def _convert_paragraph(match):
        return "</p><p>"

    def convert(self, markdown: str) -> str:
        """Convert Markdown to HTML."""
        html = markdown

        for pattern, converter in self._rules:
            html = pattern.sub(converter, html)

        # Wrap in basic structure if needed
        if not html.strip().startswith("<!DOCTYPE") and not html.strip().startswith("<html"):
            html = self._wrap_document(html)

        return html

    @staticmethod
    def _wrap_document(html: str) -> str:
        """Wrap HTML content in a complete document structure."""
        return (
            "<!DOCTYPE html>\n"
            "<html lang=\"en\">\n"
            "<head>\n"
            "    <meta charset=\"UTF-8\">\n"
            "    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
            "    <title>Markdown Document</title>\n"
            "    <style>\n"
            "        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }\n"
            "        h1, h2, h3, h4, h5, h6 { color: #2c3e50; }\n"
            "        pre { background-color: #f8f9fa; padding: 15px; border-radius: 5px; overflow-x: auto; }\n"
            "        code { background-color: #f8f9fa; padding: 2px 4px; border-radius: 3px; }\n"
            "        blockquote { border-left: 4px solid #3498db; padding-left: 15px; color: #666; }\n"
            "        img { max-width: 100%; height: auto; }\n"
            "        a { color: #3498db; text-decoration: none; }\n"
            "        a:hover { text-decoration: underline; }\n"
            "        ul, ol { margin-bottom: 15px; }\n"
            "        li { margin-bottom: 5px; }\n"
            "    </style>\n"
            "</head>\n"
            "<body>\n"
            f"<p>{html}</p>\n"
            "</body>\n"
            "</html>"
        )


class MarkdownCLI:
    """Command-line interface for the Markdown converter."""

    def __init__(self):
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser."""
        parser = argparse.ArgumentParser(
            description="Markdown to HTML Converter CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s convert input.md
  %(prog)s convert input.md -o output.html
  %(prog)s convert --dir ./docs --outdir ./html
            """
        )

        subparsers = parser.add_subparsers(title="Commands", dest="command")

        # Convert command
        convert_parser = subparsers.add_parser(
            "convert",
            help="Convert Markdown file(s) to HTML"
        )
        convert_parser.add_argument(
            "input", nargs="?", help="Input file or directory"
        )
        convert_parser.add_argument(
            "--output", "-o", help="Output file"
        )
        convert_parser.add_argument(
            "--dir", "-d", help="Input directory to process recursively"
        )
        convert_parser.add_argument(
            "--outdir", "-O", help="Output directory"
        )
        convert_parser.add_argument(
            "--overwrite", "-w", action="store_true", help="Overwrite existing files"
        )

        # Help commands
        subparsers.add_parser("help", help="Show this help message")

        return parser

    def run(self, args: Optional[List[str]] = None) -> int:
        """
        Run the CLI with the given arguments.

        Args:
            args: Command-line arguments. If None, uses sys.argv[1:].

        Returns:
            Exit code (0 for success, 1 for error).
        """
        parsed_args = self.parser.parse_args(args)

        if not parsed_args.command or parsed_args.command == "help":
            self.parser.print_help()
            return 1

        try:
            converter = MarkdownConverter()

            if parsed_args.command == "convert":
                if parsed_args.dir:
                    return self._convert_directory(
                        parsed_args.dir,
                        parsed_args.outdir,
                        converter,
                        parsed_args.overwrite
                    )
                elif parsed_args.input:
                    return self._convert_file(
                        parsed_args.input,
                        parsed_args.output,
                        converter,
                        parsed_args.overwrite
                    )
                else:
                    print("Error: Either a file or directory must be specified", file=sys.stderr)
                    return 1
            else:
                print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
                return 1

        except KeyboardInterrupt:
            print("\nOperation cancelled by user", file=sys.stderr)
            return 130
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    def _convert_file(self, input_file: str, output_file: Optional[str], converter: MarkdownConverter, overwrite: bool) -> int:
        """Convert a single file."""
        input_path = Path(input_file)
        if not input_path.exists() or not input_path.is_file():
            print(f"Error: File '{input_file}' does not exist or is not a file", file=sys.stderr)
            return 1

        # Determine output file
        if output_file:
            output_path = Path(output_file)
        else:
            output_path = input_path.with_suffix(".html")

        # Check overwrite
        if output_path.exists() and not overwrite:
            print(f"Error: Output file '{output_file}' already exists", file=sys.stderr)
            return 1

        # Read and convert
        with open(input_path, 'r', encoding='utf-8') as f:
            markdown = f.read()

        html = converter.convert(markdown)

        # Write output
        os.makedirs(output_path.parent, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        print(f"Converted '{input_file}' to '{output_path}'")
        return 0

    def _convert_directory(self, input_dir: str, output_dir: Optional[str], converter: MarkdownConverter, overwrite: bool) -> int:
        """Convert all Markdown files in a directory recursively."""
        input_path = Path(input_dir)
        if not input_path.exists() or not input_path.is_dir():
            print(f"Error: Directory '{input_dir}' does not exist or is not a directory", file=sys.stderr)
            return 1

        # Determine output directory
        if output_dir:
            output_path = Path(output_dir)
        else:
            output_path = input_path / "html"

        converted = 0
        errors = 0

        for markdown_file in input_path.rglob("*.md"):
            # Compute relative path for output
            rel_path = markdown_file.relative_to(input_path)
            output_file = output_path / rel_path.with_suffix(".html")

            # Create directory
            os.makedirs(output_file.parent, exist_ok=True)

            # Skip if exists and not overwriting
            if output_file.exists() and not overwrite:
                print(f"Warning: Skipping existing file '{output_file}'", file=sys.stderr)
                errors += 1
                continue

            # Convert file
            try:
                with open(markdown_file, 'r', encoding='utf-8') as f:
                    markdown = f.read()

                html = converter.convert(markdown)

                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(html)

                print(f"Converted '{markdown_file}' to '{output_file}'")
                converted += 1

            except Exception as e:
                print(f"Error converting '{markdown_file}': {e}", file=sys.stderr)
                errors += 1

        print(f"\nSummary: {converted} file(s) converted, {errors} error(s)")
        return 0 if errors == 0 else 1


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code.
    """
    cli = MarkdownCLI()
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
