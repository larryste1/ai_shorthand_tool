"""
Shorthand Generator - Creates AI-optimized compressed code representation.
"""

import ast
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing

from .ast_parser import ASTParser, FunctionSignature, ClassSignature
from .pattern_scanner import PatternScanner, Pattern


def _generate_single_shorthand(file_path: Path, level: int) -> Tuple[str, Dict]:
    """
    Standalone function for parallel shorthand generation.
    
    Args:
        file_path: Path to file
        level: Shorthand level
        
    Returns:
        Tuple of (shorthand_string, metrics_dict)
    """
    config = ShorthandConfig(level=level)
    generator = ShorthandGenerator(config)
    return generator.generate_file(file_path)


@dataclass
class ShorthandConfig:
    """Configuration for shorthand generation."""
    level: int = 2  # 1: signatures, 2: structure+doc, 3: semantic+patterns
    include_imports: bool = True
    include_docstrings: bool = True
    compress_body: bool = True
    add_pattern_annotations: bool = True
    max_docstring_length: int = 100
    truncate_args: int = 100
    max_imports: int = 20
    show_method_count: bool = True
    parallel: bool = True
    max_workers: int = None


class ShorthandGenerator:
    """Generate AI-optimized shorthand from Python code."""

    def __init__(self, config: ShorthandConfig = None):
        self.config = config or ShorthandConfig()
        self.parser = ASTParser()
        self.pattern_scanner = PatternScanner()
        self.all_signatures: List[FunctionSignature] = []

    def generate_file(self, file_path: Path) -> Tuple[str, Dict]:
        """
        Generate shorthand for a single file.

        Args:
            file_path: Path to Python file

        Returns:
            Tuple of (shorthand_string, metrics_dict)
        """
        # Parse file
        if not self.parser.parse_file(file_path):
            return "", {}

        # Get all signatures
        signatures = self.parser.get_all_signatures()
        self.all_signatures.extend(signatures)

        # Index for pattern detection
        self.pattern_scanner.index_signatures(signatures)

        # Generate shorthand
        lines = []

        # Header
        lines.append(f"# Shorthand: {file_path.name}")
        lines.append(f"# Path: {file_path}")

        # Imports (if enabled)
        if self.config.include_imports and self.parser.imports:
            lines.append("")
            lines.append("# Imports")
            imports_to_show = self.parser.imports[:self.config.max_imports]
            for imp in imports_to_show:
                lines.append(f"import {imp}")
            if len(self.parser.imports) > self.config.max_imports:
                lines.append(
                    f"# ... and {len(self.parser.imports) - self.config.max_imports} more"
                )

        # Constants
        if self.parser.constants:
            lines.append("")
            lines.append("# Constants")
            for const in self.parser.constants[:10]:
                lines.append(f"{const} = ...")

        # Classes
        for cls in self.parser.classes:
            lines.append("")
            lines.extend(self._generate_class_shorthand(cls))

        # Module-level functions
        for func in self.parser.functions:
            if not func.is_method:
                lines.append("")
                lines.extend(self._generate_function_shorthand(func))

        # Calculate compression
        original_lines = len(
            Path(file_path).read_text(encoding='utf-8', errors='ignore').split('\n')
        )
        shorthand_lines = len(lines)
        compression = (1 - shorthand_lines / original_lines) * 100 if original_lines else 0

        # Add metrics at top
        lines.insert(1, f"# Original: {original_lines} lines")
        lines.insert(2, f"# Shorthand: {shorthand_lines} lines")
        lines.insert(3, f"# Compression: {compression:.1f}%")
        lines.insert(4, f"# Level: {self.config.level}")
        lines.insert(
            5,
            f"# Functions: {len(self.parser.functions)}, Classes: {len(self.parser.classes)}"
        )

        return '\n'.join(lines), {
            "original_lines": original_lines,
            "shorthand_lines": shorthand_lines,
            "compression": compression,
            "functions": len(self.parser.functions),
            "classes": len(self.parser.classes),
            "imports": len(self.parser.imports),
            "constants": len(self.parser.constants)
        }

    def _generate_class_shorthand(self, cls: ClassSignature) -> List[str]:
        """Generate shorthand for a class."""
        lines = []

        bases_str = f"({', '.join(cls.bases)})" if cls.bases else ""
        lines.append(f"class {cls.name}{bases_str}:")

        # Docstring (if enabled)
        if self.config.level >= 2 and cls.docstring:
            doc = cls.docstring.split('\n')[0][:self.config.max_docstring_length]
            lines.append(f'  """{doc}..."""')

        # Pattern annotations for class methods
        if self.config.add_pattern_annotations:
            pattern_count = 0
            for method in cls.methods:
                annotations = self.pattern_scanner.get_pattern_annotations(method)
                for ann in annotations:
                    if pattern_count < 5:  # Limit annotations per class
                        lines.append(f"  # {ann}")
                        pattern_count += 1
                    break

        # Method summary
        if self.config.show_method_count:
            lines.append(f"  # methods: {len(cls.methods)}")
            method_names = [m.name for m in cls.methods[:8]]
            if len(cls.methods) > 8:
                method_names.append('...')
            lines.append(f"  # - {', '.join(method_names)}")

        # Method signatures (level 2+)
        if self.config.level >= 2:
            for method in cls.methods[:10]:  # Limit methods shown
                lines.append("")
                lines.extend(self._generate_function_shorthand(method, indent=2))
            if len(cls.methods) > 10:
                lines.append(f"  # ... and {len(cls.methods) - 10} more methods")

        return lines

    def _generate_function_shorthand(
        self,
        func: FunctionSignature,
        indent: int = 0
    ) -> List[str]:
        """Generate shorthand for a function."""
        lines = []
        prefix = "  " * indent

        returns_str = f" -> {func.returns}" if func.returns else ""

        # Truncate args if too long
        args = func.args
        if len(args) > self.config.truncate_args:
            args = args[:self.config.truncate_args] + '...'

        lines.append(f"{prefix}def {func.name}({args}){returns_str}:")

        # Docstring (if enabled)
        if self.config.level >= 2 and func.docstring:
            doc = func.docstring.split('\n')[0][:self.config.max_docstring_length]
            lines.append(f'{prefix}  """{doc}..."""')

        # Pattern annotations (if enabled)
        if self.config.add_pattern_annotations:
            annotations = self.pattern_scanner.get_pattern_annotations(func)
            for ann in annotations[:2]:  # Limit to 2 annotations
                lines.append(f"{prefix}  # {ann}")

        # Body compression
        if self.config.compress_body and self.config.level >= 2:
            if func.body_lines > 5:
                lines.append(f"{prefix}  # ... {func.body_lines} lines")
            elif func.body_lines > 0:
                lines.append(f"{prefix}  # body: {func.body_lines} lines")

        # Decorators info
        if func.decorators:
            lines.append(f"{prefix}  # @{', @'.join(func.decorators[:3])}")

        return lines

    def generate_batch(
        self,
        file_paths: List[Path],
        progress_callback=None
    ) -> Tuple[Dict[str, str], Dict[str, Dict]]:
        """
        Generate shorthand for multiple files.

        Args:
            file_paths: List of file paths
            progress_callback: Optional callback(current, total)

        Returns:
            Tuple of (shorthands_dict, metrics_dict)
        """
        if self.config.parallel and len(file_paths) > 10:
            return self._generate_batch_parallel(file_paths, progress_callback)
        else:
            return self._generate_batch_sequential(file_paths, progress_callback)

    def _generate_batch_sequential(
        self,
        file_paths: List[Path],
        progress_callback=None
    ) -> Tuple[Dict[str, str], Dict[str, Dict]]:
        """Generate shorthand sequentially."""
        shorthands = {}
        metrics = {}

        for i, file_path in enumerate(file_paths):
            if progress_callback:
                progress_callback(i + 1, len(file_paths))

            shorthand, file_metrics = self.generate_file(file_path)
            shorthands[str(file_path)] = shorthand
            metrics[str(file_path)] = file_metrics

        return shorthands, metrics

    def _generate_batch_parallel(
        self,
        file_paths: List[Path],
        progress_callback=None
    ) -> Tuple[Dict[str, str], Dict[str, Dict]]:
        """Generate shorthand in parallel using multiprocessing."""
        max_workers = self.config.max_workers or (multiprocessing.cpu_count() or 4)
        shorthands = {}
        metrics = {}

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_path = {
                executor.submit(_generate_single_shorthand, fp, self.config.level): fp
                for fp in file_paths
            }

            # Collect results
            completed = 0
            for future in as_completed(future_to_path):
                file_path = future_to_path[future]
                try:
                    shorthand, file_metrics = future.result()
                    shorthands[str(file_path)] = shorthand
                    metrics[str(file_path)] = file_metrics
                except Exception as e:
                    # Log error but continue
                    shorthands[str(file_path)] = f"# Error: {e}"
                    metrics[str(file_path)] = {"error": str(e)}

                completed += 1
                if progress_callback:
                    progress_callback(completed, len(file_paths))

        return shorthands, metrics

    def get_pattern_summary(self) -> Dict:
        """Get summary of detected patterns across all processed files."""
        return self.pattern_scanner.get_summary()

    def finalize_patterns(self) -> List[Pattern]:
        """Finalize pattern detection after all files processed."""
        return self.pattern_scanner.find_patterns()
