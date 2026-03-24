#!/usr/bin/env python3
"""
File Organizer CLI - A smart file organization and cleaning tool.

This CLI application helps organize files by type, date, or custom rules.
It can sort files into folders, find duplicates, and clean up temporary files.

Features:
- Organize files by type, date, or extension
- Find and remove duplicate files
- Clean up temporary files
- Preview actions before committing
- Custom file type mappings
- Recursive directory support
- Dry run mode for safe testing

Usage:
    python file_organizer.py organize-by-type --source ./downloads --dest ./organized
    python file_organizer.py organize-by-date --source ./photos --dest ./sorted
    python file_organizer.py find-duplicates --path ./documents
    python file_organizer.py clean-temp --path ./
"""

import argparse
import hashlib
import os
import shutil
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import (
    Dict,
    List,
    Optional,
    Set,
    Tuple,
    Callable,
    Any
)


class FileTypeCategory(Enum):
    """File type categories for organization."""
    IMAGES = "Images"
    VIDEOS = "Videos"
    AUDIO = "Audio"
    DOCUMENTS = "Documents"
    ARCHIVES = "Archives"
    CODE = "Code"
    EXECUTABLES = "Executables"
    DATA = "Data"
    OTHERS = "Others"


# Default file type mappings
DEFAULT_TYPE_MAPPING: Dict[FileTypeCategory, Set[str]] = {
    FileTypeCategory.IMAGES: {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif",
        ".svg", ".webp", ".ico", ".raw", ".psd", ".ai", ".eps"
    },
    FileTypeCategory.VIDEOS: {
        ".mp4", ".avi", ".mov", ".wmv", ".mkv", ".flv", ".webm",
        ".m4v", ".3gp", ".mpg", ".mpeg", ".vob"
    },
    FileTypeCategory.AUDIO: {
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a",
        ".aiff", ".ape", ".alac", ".dsd"
    },
    FileTypeCategory.DOCUMENTS: {
        ".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx",
        ".csv", ".ppt", ".pptx", ".odp", ".md", ".html", ".htm", ".epub",
        ".mobi", ".pages", ".numbers", ".key"
    },
    FileTypeCategory.ARCHIVES: {
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".z",
        ".iso", ".dmg", ".cab", ".deb", ".rpm", ".pkg"
    },
    FileTypeCategory.CODE: {
        ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".cpp", ".cc",
        ".h", ".hpp", ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".kt",
        ".scala", ".sh", ".bat", ".ps1", ".sql", ".r", ".m", ".mat", ".json",
        ".xml", ".yaml", ".yml", ".ini", ".cfg", ".conf", ".toml"
    },
    FileTypeCategory.EXECUTABLES: {
        ".exe", ".msi", ".app", ".dmg", ".pkg", ".deb", ".rpm", ".run"
    },
    FileTypeCategory.DATA: {
        ".db", ".sqlite", ".sql", ".json", ".xml", ".csv", ".tsv", ".parquet",
        ".h5", ".hdf5", ".mat", ".sas7bdat", ".dta", ".rda", ".rds"
    }
}


# Temporary file patterns and extensions
TEMP_PATTERNS = {
    "~$*", "*.tmp", "*.temp", "*.bak", "*.backup",
    "*~", ".DS_Store", "Thumbs.db", "desktop.ini"
}
TEMP_EXTENSIONS = {".tmp", ".temp", ".bak", ".backup"}


@dataclass
class FileInfo:
    """Represents a file with its metadata."""
    path: str
    name: str
    size: int
    created: float
    modified: float
    extension: str
    md5_hash: Optional[str] = None

    def __post_init__(self):
        """Initialize derived attributes."""
        self.path_obj = Path(self.path)


@dataclass
class FileOperation:
    """Represents a file operation to be performed."""
    operation: str  # 'move', 'copy', 'delete', 'rename'
    source: str
    destination: Optional[str] = None
    file_info: Optional[FileInfo] = None


class FileAnalyzer:
    """Analyzes files and provides file metadata."""

    @staticmethod
    def get_file_info(file_path: str, compute_hash: bool = False) -> FileInfo:
        """
        Get comprehensive information about a file.

        Args:
            file_path: Path to the file.
            compute_hash: Whether to compute MD5 hash (slower).

        Returns:
            FileInfo object with file metadata.

        Raises:
            FileNotFoundError: If the file doesn't exist.
            OSError: If there's an error accessing the file.
        """
        path_obj = Path(file_path)

        if not path_obj.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not path_obj.is_file():
            raise OSError(f"Not a file: {file_path}")

        stat = path_obj.stat()
        extension = path_obj.suffix.lower()

        file_info = FileInfo(
            path=str(path_obj.absolute()),
            name=path_obj.name,
            size=stat.st_size,
            created=stat.st_ctime,
            modified=stat.st_mtime,
            extension=extension
        )

        if compute_hash:
            file_info.md5_hash = FileAnalyzer.compute_md5(file_path)

        return file_info

    @staticmethod
    def compute_md5(file_path: str, chunk_size: int = 8192) -> str:
        """
        Compute MD5 hash of a file.

        Args:
            file_path: Path to the file.
            chunk_size: Size of chunks to read at a time.

        Returns:
            MD5 hash string.
        """
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()

    @staticmethod
    def get_category(extension: str, type_mapping: Optional[Dict] = None) -> FileTypeCategory:
        """
        Get the category for a file extension.

        Args:
            extension: File extension (with or without leading dot).
            type_mapping: Custom type mapping (uses default if None).

        Returns:
            FileTypeCategory for the extension.
        """
        mapping = type_mapping or DEFAULT_TYPE_MAPPING
        ext = extension.lower()
        if not ext.startswith("."):
            ext = f".{ext}"

        for category, extensions in mapping.items():
            if ext in extensions:
                return category

        return FileTypeCategory.OTHERS


class FileScanner:
    """Scans directories for files."""

    @staticmethod
    def scan_directory(
        directory: str,
        recursive: bool = True,
        include_hidden: bool = False
    ) -> List[str]:
        """
        Scan a directory for files.

        Args:
            directory: Directory to scan.
            recursive: Whether to scan subdirectories.
            include_hidden: Whether to include hidden files.

        Returns:
            List of file paths.
        """
        directory_path = Path(directory)

        if not directory_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        if not directory_path.is_dir():
            raise OSError(f"Not a directory: {directory}")

        files: List[str] = []

        if recursive:
            for root, _, filenames in os.walk(directory_path):
                root_path = Path(root)
                for filename in filenames:
                    if not include_hidden and filename.startswith("."):
                        continue
                    files.append(str(root_path / filename))
        else:
            for item in directory_path.iterdir():
                if item.is_file():
                    if not include_hidden and item.name.startswith("."):
                        continue
                    files.append(str(item))

        return files

    @staticmethod
    def scan_by_extension(
        directory: str,
        extensions: Set[str],
        recursive: bool = True
    ) -> List[str]:
        """
        Scan a directory for files with specific extensions.

        Args:
            directory: Directory to scan.
            extensions: Set of extensions to include.
            recursive: Whether to scan subdirectories.

        Returns:
            List of file paths.
        """
        all_files = FileScanner.scan_directory(directory, recursive)
        extensions_lower = {ext.lower() if ext.startswith(".") else f".{ext.lower()}"
                           for ext in extensions}

        return [
            file_path for file_path in all_files
            if Path(file_path).suffix.lower() in extensions_lower
        ]

    @staticmethod
    def scan_temp_files(
        directory: str,
        recursive: bool = True
    ) -> List[str]:
        """
        Scan a directory for temporary files.

        Args:
            directory: Directory to scan.
            recursive: Whether to scan subdirectories.

        Returns:
            List of temporary file paths.
        """
        all_files = FileScanner.scan_directory(directory, recursive, include_hidden=True)
        temp_files: List[str] = []

        for file_path in all_files:
            path_obj = Path(file_path)
            extension = path_obj.suffix.lower()

            # Check by extension
            if extension in TEMP_EXTENSIONS:
                temp_files.append(file_path)
                continue

            # Check by filename patterns
            filename = path_obj.name
            if filename in ["Thumbs.db", "desktop.ini", ".DS_Store"]:
                temp_files.append(file_path)
                continue

            # Check wildcard patterns
            if filename.startswith("~$"):
                temp_files.append(file_path)
                continue

            if filename.endswith("~"):
                temp_files.append(file_path)
                continue

        return temp_files


class DuplicateFinder:
    """Finds duplicate files in a directory."""

    @staticmethod
    def find_duplicates(
        directory: str,
        recursive: bool = True,
        min_size: int = 1
    ) -> Dict[str, List[FileInfo]]:
        """
        Find duplicate files in a directory.

        Args:
            directory: Directory to scan.
            recursive: Whether to scan subdirectories.
            min_size: Minimum file size to consider (bytes).

        Returns:
            Dictionary mapping MD5 hash to list of duplicate files.
        """
        files = FileScanner.scan_directory(directory, recursive)

        # First group by size for efficiency
        files_by_size: Dict[int, List[str]] = {}
        for file_path in files:
            try:
                size = Path(file_path).stat().st_size
                if size >= min_size:
                    if size not in files_by_size:
                        files_by_size[size] = []
                    files_by_size[size].append(file_path)
            except OSError:
                continue

        # Now compute hashes only for files with same size
        duplicates: Dict[str, List[FileInfo]] = {}

        for size, file_list in files_by_size.items():
            if len(file_list) < 2:
                continue

            for file_path in file_list:
                try:
                    file_info = FileAnalyzer.get_file_info(file_path, compute_hash=True)

                    if file_info.md5_hash:
                        if file_info.md5_hash not in duplicates:
                            duplicates[file_info.md5_hash] = []
                        duplicates[file_info.md5_hash].append(file_info)
                except OSError:
                    continue

        # Filter out non-duplicates
        return {
            md5_hash: file_list
            for md5_hash, file_list in duplicates.items()
            if len(file_list) > 1
        }


class FileOrganizer:
    """Organizes files according to various rules."""

    def __init__(self, dry_run: bool = False):
        """
        Initialize the file organizer.

        Args:
            dry_run: If True, don't actually perform operations.
        """
        self.dry_run = dry_run
        self.operations: List[FileOperation] = []

    def organize_by_type(
        self,
        source_dir: str,
        dest_dir: str,
        type_mapping: Optional[Dict] = None,
        recursive: bool = True,
        move: bool = True
    ) -> List[FileOperation]:
        """
        Organize files into category folders.

        Args:
            source_dir: Source directory.
            dest_dir: Destination directory.
            type_mapping: Custom type mapping.
            recursive: Whether to process subdirectories.
            move: If True, move files; if False, copy them.

        Returns:
            List of operations performed.
        """
        files = FileScanner.scan_directory(source_dir, recursive)
        operations: List[FileOperation] = []
        dest_path = Path(dest_dir)

        for file_path in files:
            try:
                file_info = FileAnalyzer.get_file_info(file_path)
                category = FileAnalyzer.get_category(file_info.extension, type_mapping)

                category_dir = dest_path / category.value
                if not self.dry_run:
                    category_dir.mkdir(parents=True, exist_ok=True)

                dest_file = category_dir / file_info.name

                # Handle duplicate filenames
                dest_file = self._get_unique_path(dest_file)

                operation = FileOperation(
                    operation="move" if move else "copy",
                    source=file_path,
                    destination=str(dest_file),
                    file_info=file_info
                )
                operations.append(operation)

                if not self.dry_run:
                    if move:
                        shutil.move(file_path, dest_file)
                    else:
                        shutil.copy2(file_path, dest_file)

            except OSError:
                continue

        self.operations.extend(operations)
        return operations

    def organize_by_date(
        self,
        source_dir: str,
        dest_dir: str,
        date_format: str = "%Y/%m",
        use_modified: bool = True,
        recursive: bool = True,
        move: bool = True
    ) -> List[FileOperation]:
        """
        Organize files into date-based folders.

        Args:
            source_dir: Source directory.
            dest_dir: Destination directory.
            date_format: Date format for folder structure.
            use_modified: Use modified time if True, created time if False.
            recursive: Whether to process subdirectories.
            move: If True, move files; if False, copy them.

        Returns:
            List of operations performed.
        """
        files = FileScanner.scan_directory(source_dir, recursive)
        operations: List[FileOperation] = []
        dest_path = Path(dest_dir)

        for file_path in files:
            try:
                file_info = FileAnalyzer.get_file_info(file_path)
                timestamp = file_info.modified if use_modified else file_info.created
                date_obj = datetime.fromtimestamp(timestamp)
                date_folder = date_obj.strftime(date_format)

                date_dir = dest_path / date_folder
                if not self.dry_run:
                    date_dir.mkdir(parents=True, exist_ok=True)

                dest_file = date_dir / file_info.name
                dest_file = self._get_unique_path(dest_file)

                operation = FileOperation(
                    operation="move" if move else "copy",
                    source=file_path,
                    destination=str(dest_file),
                    file_info=file_info
                )
                operations.append(operation)

                if not self.dry_run:
                    if move:
                        shutil.move(file_path, dest_file)
                    else:
                        shutil.copy2(file_path, dest_file)

            except OSError:
                continue

        self.operations.extend(operations)
        return operations

    def organize_by_extension(
        self,
        source_dir: str,
        dest_dir: str,
        recursive: bool = True,
        move: bool = True
    ) -> List[FileOperation]:
        """
        Organize files into extension-based folders.

        Args:
            source_dir: Source directory.
            dest_dir: Destination directory.
            recursive: Whether to process subdirectories.
            move: If True, move files; if False, copy them.

        Returns:
            List of operations performed.
        """
        files = FileScanner.scan_directory(source_dir, recursive)
        operations: List[FileOperation] = []
        dest_path = Path(dest_dir)

        for file_path in files:
            try:
                file_info = FileAnalyzer.get_file_info(file_path)
                extension = file_info.extension.lower()
                if not extension:
                    extension = "no_extension"
                else:
                    extension = extension[1:]  # Remove leading dot

                ext_dir = dest_path / extension
                if not self.dry_run:
                    ext_dir.mkdir(parents=True, exist_ok=True)

                dest_file = ext_dir / file_info.name
                dest_file = self._get_unique_path(dest_file)

                operation = FileOperation(
                    operation="move" if move else "copy",
                    source=file_path,
                    destination=str(dest_file),
                    file_info=file_info
                )
                operations.append(operation)

                if not self.dry_run:
                    if move:
                        shutil.move(file_path, dest_file)
                    else:
                        shutil.copy2(file_path, dest_file)

            except OSError:
                continue

        self.operations.extend(operations)
        return operations

    def clean_temp_files(
        self,
        directory: str,
        recursive: bool = True
    ) -> List[FileOperation]:
        """
        Delete temporary files.

        Args:
            directory: Directory to clean.
            recursive: Whether to clean subdirectories.

        Returns:
            List of operations performed.
        """
        temp_files = FileScanner.scan_temp_files(directory, recursive)
        operations: List[FileOperation] = []

        for file_path in temp_files:
            try:
                file_info = FileAnalyzer.get_file_info(file_path)

                operation = FileOperation(
                    operation="delete",
                    source=file_path,
                    file_info=file_info
                )
                operations.append(operation)

                if not self.dry_run:
                    os.remove(file_path)

            except OSError:
                continue

        self.operations.extend(operations)
        return operations

    def delete_duplicates(
        self,
        duplicates: Dict[str, List[FileInfo]],
        keep: str = "first"
    ) -> List[FileOperation]:
        """
        Delete duplicate files.

        Args:
            duplicates: Dictionary of duplicates (from find_duplicates).
            keep: Which copy to keep ('first', 'last', 'newest', 'oldest').

        Returns:
            List of operations performed.
        """
        operations: List[FileOperation] = []

        for md5_hash, file_list in duplicates.items():
            if len(file_list) < 2:
                continue

            # Determine which file to keep
            if keep == "first":
                keep_index = 0
            elif keep == "last":
                keep_index = -1
            elif keep == "newest":
                keep_index = max(range(len(file_list)),
                               key=lambda i: file_list[i].modified)
            elif keep == "oldest":
                keep_index = min(range(len(file_list)),
                               key=lambda i: file_list[i].modified)
            else:
                keep_index = 0

            # Delete others
            for i, file_info in enumerate(file_list):
                if i == keep_index:
                    continue

                operation = FileOperation(
                    operation="delete",
                    source=file_info.path,
                    file_info=file_info
                )
                operations.append(operation)

                if not self.dry_run:
                    try:
                        os.remove(file_info.path)
                    except OSError:
                        continue

        self.operations.extend(operations)
        return operations

    @staticmethod
    def _get_unique_path(path: Path) -> Path:
        """
        Get a unique path by appending numbers if file exists.

        Args:
            path: Original path.

        Returns:
            Unique path that doesn't exist yet.
        """
        if not path.exists():
            return path

        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        counter = 1

        while True:
            new_path = parent / f"{stem}_{counter}{suffix}"
            if not new_path.exists():
                return new_path
            counter += 1


class FileOrganizerCLI:
    """Command-line interface for the File Organizer application."""

    def __init__(self):
        """Initialize the CLI."""
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser."""
        parser = argparse.ArgumentParser(
            description="File Organizer CLI - Organize, sort, and clean up files",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s organize-by-type --source ./downloads --dest ./organized
  %(prog)s organize-by-date --source ./photos --dest ./sorted
  %(prog)s organize-by-extension --source ./documents --dest ./by-ext
  %(prog)s find-duplicates --path ./downloads
  %(prog)s delete-duplicates --path ./downloads --keep newest
  %(prog)s clean-temp --path ./
  %(prog)s organize-by-type --source ./downloads --dest ./organized --dry-run
            """
        )

        # Global arguments
        parser.add_argument(
            "--dry-run", "-n",
            action="store_true",
            help="Preview actions without making changes"
        )
        parser.add_argument(
            "--quiet", "-q",
            action="store_true",
            help="Suppress output"
        )

        subparsers = parser.add_subparsers(title="Commands", dest="command")

        # Organize by type command
        organize_type = subparsers.add_parser(
            "organize-by-type",
            help="Organize files into category folders"
        )
        organize_type.add_argument("--source", "-s", required=True, help="Source directory")
        organize_type.add_argument("--dest", "-d", required=True, help="Destination directory")
        organize_type.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )
        organize_type.add_argument(
            "--copy",
            action="store_true",
            help="Copy files instead of moving"
        )

        # Organize by date command
        organize_date = subparsers.add_parser(
            "organize-by-date",
            help="Organize files into date-based folders"
        )
        organize_date.add_argument("--source", "-s", required=True, help="Source directory")
        organize_date.add_argument("--dest", "-d", required=True, help="Destination directory")
        organize_date.add_argument(
            "--format", "-f",
            default="%Y/%m",
            help="Date format (default: %%Y/%%m)"
        )
        organize_date.add_argument(
            "--created",
            action="store_true",
            help="Use creation date instead of modification date"
        )
        organize_date.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )
        organize_date.add_argument(
            "--copy",
            action="store_true",
            help="Copy files instead of moving"
        )

        # Organize by extension command
        organize_ext = subparsers.add_parser(
            "organize-by-extension",
            help="Organize files into extension-based folders"
        )
        organize_ext.add_argument("--source", "-s", required=True, help="Source directory")
        organize_ext.add_argument("--dest", "-d", required=True, help="Destination directory")
        organize_ext.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )
        organize_ext.add_argument(
            "--copy",
            action="store_true",
            help="Copy files instead of moving"
        )

        # Find duplicates command
        find_dups = subparsers.add_parser(
            "find-duplicates",
            help="Find duplicate files"
        )
        find_dups.add_argument("--path", "-p", required=True, help="Directory to scan")
        find_dups.add_argument(
            "--min-size",
            type=int,
            default=1,
            help="Minimum file size in bytes (default: 1)"
        )
        find_dups.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )

        # Delete duplicates command
        delete_dups = subparsers.add_parser(
            "delete-duplicates",
            help="Delete duplicate files"
        )
        delete_dups.add_argument("--path", "-p", required=True, help="Directory to scan")
        delete_dups.add_argument(
            "--keep",
            choices=["first", "last", "newest", "oldest"],
            default="first",
            help="Which copy to keep (default: first)"
        )
        delete_dups.add_argument(
            "--min-size",
            type=int,
            default=1,
            help="Minimum file size in bytes (default: 1)"
        )
        delete_dups.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )

        # Clean temp command
        clean_temp = subparsers.add_parser(
            "clean-temp",
            help="Clean temporary files"
        )
        clean_temp.add_argument("--path", "-p", required=True, help="Directory to clean")
        clean_temp.add_argument(
            "--no-recursive",
            action="store_true",
            help="Don't process subdirectories"
        )

        return parser

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    def _print_operations_summary(self, operations: List[FileOperation]) -> None:
        """Print a summary of operations."""
        if not operations:
            print("No files to process.")
            return

        operations_by_type: Dict[str, List[FileOperation]] = {}
        total_size = 0

        for op in operations:
            if op.operation not in operations_by_type:
                operations_by_type[op.operation] = []
            operations_by_type[op.operation].append(op)
            if op.file_info:
                total_size += op.file_info.size

        print("\nSummary:")
        print("-" * 60)
        for op_type, ops in operations_by_type.items():
            print(f"  {op_type.capitalize()}: {len(ops)} files")
        print(f"  Total size: {self._format_size(total_size)}")
        print("-" * 60)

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
            organizer = FileOrganizer(dry_run=parsed_args.dry_run)
            operations: List[FileOperation] = []

            if parsed_args.dry_run and not parsed_args.quiet:
                print("=== DRY RUN - No changes will be made ===")
                print()

            if parsed_args.command == "organize-by-type":
                if not parsed_args.quiet:
                    print(f"Organizing files by type from '{parsed_args.source}' to '{parsed_args.dest}'...")

                operations = organizer.organize_by_type(
                    source_dir=parsed_args.source,
                    dest_dir=parsed_args.dest,
                    recursive=not parsed_args.no_recursive,
                    move=not parsed_args.copy
                )

            elif parsed_args.command == "organize-by-date":
                if not parsed_args.quiet:
                    print(f"Organizing files by date from '{parsed_args.source}' to '{parsed_args.dest}'...")

                operations = organizer.organize_by_date(
                    source_dir=parsed_args.source,
                    dest_dir=parsed_args.dest,
                    date_format=parsed_args.format,
                    use_modified=not parsed_args.created,
                    recursive=not parsed_args.no_recursive,
                    move=not parsed_args.copy
                )

            elif parsed_args.command == "organize-by-extension":
                if not parsed_args.quiet:
                    print(f"Organizing files by extension from '{parsed_args.source}' to '{parsed_args.dest}'...")

                operations = organizer.organize_by_extension(
                    source_dir=parsed_args.source,
                    dest_dir=parsed_args.dest,
                    recursive=not parsed_args.no_recursive,
                    move=not parsed_args.copy
                )

            elif parsed_args.command == "find-duplicates":
                if not parsed_args.quiet:
                    print(f"Scanning for duplicates in '{parsed_args.path}'...")

                duplicates = DuplicateFinder.find_duplicates(
                    directory=parsed_args.path,
                    recursive=not parsed_args.no_recursive,
                    min_size=parsed_args.min_size
                )

                if duplicates:
                    print(f"\nFound {len(duplicates)} set(s) of duplicates:\n")
                    for md5_hash, file_list in duplicates.items():
                        print(f"MD5: {md5_hash}")
                        total_size = sum(f.size for f in file_list)
                        for file_info in file_list:
                            modified = datetime.fromtimestamp(file_info.modified).strftime("%Y-%m-%d %H:%M")
                            print(f"  - {file_info.path} ({self._format_size(file_info.size)}, {modified})")
                        print()
                else:
                    print("No duplicates found.")

                return 0

            elif parsed_args.command == "delete-duplicates":
                if not parsed_args.quiet:
                    print(f"Scanning for duplicates in '{parsed_args.path}'...")

                duplicates = DuplicateFinder.find_duplicates(
                    directory=parsed_args.path,
                    recursive=not parsed_args.no_recursive,
                    min_size=parsed_args.min_size
                )

                if duplicates:
                    operations = organizer.delete_duplicates(duplicates, keep=parsed_args.keep)
                else:
                    if not parsed_args.quiet:
                        print("No duplicates found.")
                    return 0

            elif parsed_args.command == "clean-temp":
                if not parsed_args.quiet:
                    print(f"Cleaning temporary files in '{parsed_args.path}'...")

                operations = organizer.clean_temp_files(
                    directory=parsed_args.path,
                    recursive=not parsed_args.no_recursive
                )

            else:
                print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
                return 1

            if not parsed_args.quiet:
                self._print_operations_summary(operations)

            if parsed_args.dry_run and operations and not parsed_args.quiet:
                print("\n=== DRY RUN COMPLETED ===")

            return 0

        except KeyboardInterrupt:
            print("\nOperation cancelled by user", file=sys.stderr)
            return 130
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        except PermissionError as e:
            print(f"Permission error: {e}", file=sys.stderr)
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
    cli = FileOrganizerCLI()
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
