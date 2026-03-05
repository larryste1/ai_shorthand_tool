"""
File Discovery - Finds and filters source code files.
"""

import os
from pathlib import Path
from typing import List, Set, Dict, Any
from dataclasses import dataclass


@dataclass
class FileInfo:
    """Information about a discovered file."""
    path: Path
    size: int
    lines: int
    extension: str
    relative_path: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": str(self.path),
            "size": self.size,
            "lines": self.lines,
            "extension": self.extension,
            "relative_path": self.relative_path
        }


class FileDiscovery:
    """Discover and filter source code files in a directory."""

    DEFAULT_EXCLUDE_DIRS = {
        '__pycache__', 'node_modules', '.git', 'venv', 'env',
        '.venv', 'build', 'dist', 'egg-info', '.pytest_cache',
        '.mypy_cache', '.tox', '.eggs', '*cache*', 'vendor'
    }

    DEFAULT_EXTENSIONS = {'.py', '.go', '.js', '.ts', '.jsx', '.tsx'}

    def __init__(
        self,
        extensions: Set[str] = None,
        exclude_dirs: Set[str] = None,
        max_size_mb: float = 10.0
    ):
        self.extensions = extensions or self.DEFAULT_EXTENSIONS
        self.exclude_dirs = exclude_dirs or self.DEFAULT_EXCLUDE_DIRS
        self.max_size_bytes = int(max_size_mb * 1024 * 1024)

    def find_files(self, directory: Path) -> List[FileInfo]:
        """
        Find all source code files in directory.

        Args:
            directory: Root directory to search

        Returns:
            List of FileInfo objects

        Raises:
            FileNotFoundError: If directory doesn't exist
            SecurityError: If path traversal detected
        """
        files = []
        directory = Path(directory).resolve()

        # Security: Validate directory path
        self._validate_directory(directory)

        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        if not directory.is_dir():
            raise ValueError(f"Not a directory: {directory}")

        for root, dirs, filenames in os.walk(directory):
            # Security: Skip symlinked directories to prevent loops
            dirs[:] = [
                d for d in dirs
                if not self._is_excluded(d) and not self._is_symlink(os.path.join(root, d))
            ]

            for filename in filenames:
                # Security: Skip symlinks and hidden files
                if filename.startswith('.'):
                    continue

                file_path = Path(root) / filename

                # Security: Skip symlinks
                if file_path.is_symlink():
                    continue

                # Check extension
                if file_path.suffix not in self.extensions:
                    continue

                # Check size
                try:
                    size = file_path.stat().st_size
                    if size > self.max_size_bytes:
                        continue

                    # Count lines
                    lines = self._count_lines(file_path)

                    # Create relative path
                    try:
                        relative = file_path.relative_to(directory)
                    except ValueError:
                        relative = file_path.name

                    files.append(FileInfo(
                        path=file_path,
                        size=size,
                        lines=lines,
                        extension=file_path.suffix,
                        relative_path=str(relative)
                    ))

                except (OSError, IOError):
                    continue

        return files

    def _is_excluded(self, dirname: str) -> bool:
        """Check if directory should be excluded."""
        dirname_lower = dirname.lower()
        for pattern in self.exclude_dirs:
            if pattern in dirname_lower or dirname_lower in pattern:
                return True
        return False

    def _is_symlink(self, path: str) -> bool:
        """Check if path is a symlink."""
        try:
            return os.path.islink(path)
        except (OSError, IOError):
            return False

    def _validate_directory(self, directory: Path) -> None:
        """
        Validate directory path for security.

        Raises:
            ValueError: If path contains traversal attempts
        """
        # Check for path traversal attempts
        path_str = str(directory)
        if '..' in path_str.split(os.sep):
            raise ValueError(f"Path traversal not allowed: {directory}")

        # Ensure path is absolute after resolution
        if not directory.is_absolute():
            raise ValueError(f"Path must be absolute: {directory}")

        # Check for suspicious patterns
        suspicious = ['$', '`', '(', ')', '|', ';', '&']
        for char in suspicious:
            if char in path_str:
                raise ValueError(f"Invalid character in path: {char}")

    def _count_lines(self, file_path: Path) -> int:
        """Count non-empty lines in file."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for line in f if line.strip())
        except (OSError, IOError):
            return 0

    def filter_by_size(
        self,
        files: List[FileInfo],
        max_size_mb: float = None
    ) -> List[FileInfo]:
        """Filter files by maximum size."""
        max_bytes = int((max_size_mb or (self.max_size_bytes / 1024 / 1024)) * 1024 * 1024)
        return [f for f in files if f.size <= max_bytes]

    def filter_by_extension(
        self,
        files: List[FileInfo],
        extensions: Set[str] = None
    ) -> List[FileInfo]:
        """Filter files by extension."""
        exts = extensions or self.extensions
        return [f for f in files if f.extension in exts]

    def get_summary(self, files: List[FileInfo]) -> Dict[str, Any]:
        """Get summary statistics for discovered files."""
        if not files:
            return {
                "total_files": 0,
                "total_size": 0,
                "total_lines": 0,
                "by_extension": {}
            }

        by_extension: Dict[str, int] = {}
        for f in files:
            by_extension[f.extension] = by_extension.get(f.extension, 0) + 1

        return {
            "total_files": len(files),
            "total_size": sum(f.size for f in files),
            "total_lines": sum(f.lines for f in files),
            "by_extension": by_extension,
            "average_file_size": sum(f.size for f in files) / len(files),
            "average_file_lines": sum(f.lines for f in files) / len(files)
        }
