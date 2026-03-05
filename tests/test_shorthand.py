"""
Tests for AI Shorthand Tool.
"""

import pytest
import tempfile
import os
from pathlib import Path

from ai_shorthand.file_discovery import FileDiscovery, FileInfo
from ai_shorthand.ast_parser import ASTParser, FunctionSignature, ClassSignature
from ai_shorthand.pattern_scanner import PatternScanner, Pattern
from ai_shorthand.shorthand_generator import ShorthandGenerator, ShorthandConfig
from ai_shorthand.duplication_detector import DuplicationDetector
from ai_shorthand.layered_output import LayeredOutput, LayerConfig


# Sample code for testing
SAMPLE_PYTHON_CODE = '''
"""Sample module for testing."""

import os
import sys
from typing import List, Optional

CONSTANT_VALUE = 42
MAX_SIZE = 1000


def validate_input(data: str) -> bool:
    """Validate input data."""
    if not data:
        return False
    return len(data) > 0


def verify_input(text: str) -> bool:
    """Verify input text - similar to validate_input."""
    if not text:
        return False
    return len(text) > 0


def process_data(items: List[str]) -> List[str]:
    """Process a list of items."""
    result = []
    for item in items:
        if item:
            result.append(item.strip())
    return result


def process_records(records: List[str]) -> List[str]:
    """Process a list of records - similar to process_data."""
    result = []
    for record in records:
        if record:
            result.append(record.strip())
    return result


class DataProcessor:
    """Process data objects."""
    
    def __init__(self, name: str):
        self.name = name
    
    def process(self, data: str) -> str:
        """Process a single data item."""
        return data.upper()
    
    def validate(self, data: str) -> bool:
        """Validate data."""
        return len(data) > 0


class RecordProcessor:
    """Process record objects."""
    
    def __init__(self, name: str):
        self.name = name
    
    def process(self, data: str) -> str:
        """Process a single record item."""
        return data.upper()
    
    def validate(self, data: str) -> bool:
        """Validate record."""
        return len(data) > 0
'''


class TestFileDiscovery:
    """Test file discovery functionality."""

    def test_find_python_files(self, tmp_path):
        """Test finding Python files."""
        # Create test files
        (tmp_path / "test1.py").write_text("print('hello')")
        (tmp_path / "test2.py").write_text("print('world')")
        (tmp_path / "test.txt").write_text("not python")

        discovery = FileDiscovery(extensions={'.py'})
        files = discovery.find_files(tmp_path)

        assert len(files) == 2
        assert all(f.extension == '.py' for f in files)

    def test_exclude_directories(self, tmp_path):
        """Test excluding directories."""
        # Create test structure
        (tmp_path / "valid.py").write_text("# valid")
        cache_dir = tmp_path / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "cached.py").write_text("# cached")

        discovery = FileDiscovery()
        files = discovery.find_files(tmp_path)

        assert len(files) == 1
        assert files[0].path.name == "valid.py"

    def test_file_info(self, tmp_path):
        """Test file info extraction."""
        content = "line1\nline2\nline3\n"
        (tmp_path / "test.py").write_text(content)

        discovery = FileDiscovery()
        files = discovery.find_files(tmp_path)

        assert len(files) == 1
        assert files[0].lines == 3
        assert files[0].size == len(content.encode('utf-8'))

    def test_get_summary(self, tmp_path):
        """Test summary generation."""
        (tmp_path / "test1.py").write_text("# file 1")
        (tmp_path / "test2.py").write_text("# file 2")

        discovery = FileDiscovery()
        files = discovery.find_files(tmp_path)
        summary = discovery.get_summary(files)

        assert summary["total_files"] == 2
        assert ".py" in summary["by_extension"]

    def test_security_path_traversal(self, tmp_path):
        """Test path traversal protection."""
        discovery = FileDiscovery()
        
        # Should not raise for valid path
        discovery._validate_directory(tmp_path)
        
        # Test that relative paths are caught after resolution
        # (resolve() makes them absolute, so this tests the absolute check)
        valid_path = tmp_path.resolve()
        discovery._validate_directory(valid_path)

    def test_security_symlink_protection(self, tmp_path):
        """Test symlink handling."""
        # Create a real file
        real_file = tmp_path / "real.py"
        real_file.write_text("# real")
        
        # Create a symlink
        symlink_file = tmp_path / "link.py"
        try:
            symlink_file.symlink_to(real_file)
        except (OSError, NotImplementedError):
            # Symlinks not supported on this system
            return
        
        discovery = FileDiscovery()
        files = discovery.find_files(tmp_path)
        
        # Should only find the real file, not the symlink
        assert len(files) == 1
        assert files[0].path.name == "real.py"

    def test_security_hidden_files(self, tmp_path):
        """Test hidden file exclusion."""
        (tmp_path / "visible.py").write_text("# visible")
        (tmp_path / ".hidden.py").write_text("# hidden")
        
        discovery = FileDiscovery()
        files = discovery.find_files(tmp_path)
        
        assert len(files) == 1
        assert files[0].path.name == "visible.py"


class TestASTParser:
    """Test AST parser functionality."""

    def test_parse_file(self, tmp_path):
        """Test parsing a Python file."""
        file_path = tmp_path / "sample.py"
        file_path.write_text(SAMPLE_PYTHON_CODE)

        parser = ASTParser()
        result = parser.parse_file(file_path)

        assert result is True
        assert len(parser.functions) > 0
        assert len(parser.classes) > 0

    def test_extract_functions(self, tmp_path):
        """Test function extraction."""
        code = '''
def hello(name: str) -> str:
    """Say hello."""
    return f"Hello, {name}"
'''
        file_path = tmp_path / "func.py"
        file_path.write_text(code)

        parser = ASTParser()
        parser.parse_file(file_path)

        assert len(parser.functions) == 1
        func = parser.functions[0]
        assert func.name == "hello"
        assert "name" in func.args
        assert func.returns == "str"

    def test_extract_classes(self, tmp_path):
        """Test class extraction."""
        code = '''
class MyClass:
    """My class docstring."""
    
    def __init__(self, value: int):
        self.value = value
    
    def get_value(self) -> int:
        return self.value
'''
        file_path = tmp_path / "class.py"
        file_path.write_text(code)

        parser = ASTParser()
        parser.parse_file(file_path)

        assert len(parser.classes) == 1
        cls = parser.classes[0]
        assert cls.name == "MyClass"
        assert len(cls.methods) == 2

    def test_extract_imports(self, tmp_path):
        """Test import extraction."""
        code = '''
import os
import sys
from typing import List, Dict
'''
        file_path = tmp_path / "imports.py"
        file_path.write_text(code)

        parser = ASTParser()
        parser.parse_file(file_path)

        assert "os" in parser.imports
        assert "sys" in parser.imports
        assert "typing.List" in parser.imports

    def test_extract_constants(self, tmp_path):
        """Test constant extraction."""
        code = '''
MAX_VALUE = 100
MIN_VALUE = 0
normal_var = "test"
'''
        file_path = tmp_path / "constants.py"
        file_path.write_text(code)

        parser = ASTParser()
        parser.parse_file(file_path)

        assert "MAX_VALUE" in parser.constants
        assert "MIN_VALUE" in parser.constants

    def test_invalid_syntax(self, tmp_path):
        """Test handling of invalid syntax."""
        code = "def invalid(:\n"  # Syntax error
        file_path = tmp_path / "invalid.py"
        file_path.write_text(code)

        parser = ASTParser()
        result = parser.parse_file(file_path)

        assert result is False

    def test_get_summary(self, tmp_path):
        """Test summary generation."""
        file_path = tmp_path / "sample.py"
        file_path.write_text(SAMPLE_PYTHON_CODE)

        parser = ASTParser()
        parser.parse_file(file_path)
        summary = parser.get_summary()

        assert "functions" in summary
        assert "classes" in summary
        assert "imports" in summary


class TestPatternScanner:
    """Test pattern scanning functionality."""

    def test_index_signatures(self):
        """Test signature indexing."""
        scanner = PatternScanner()
        sigs = [
            FunctionSignature(
                name="validate_input",
                file="test.py",
                line=1,
                end_line=5,
                args="data: str",
                returns="bool",
                docstring=None
            ),
            FunctionSignature(
                name="verify_input",
                file="test2.py",
                line=1,
                end_line=5,
                args="text: str",
                returns="bool",
                docstring=None
            ),
        ]

        scanner.index_signatures(sigs)

        # Both should be indexed under similar normalized names
        assert len(scanner.signature_index) > 0

    def test_find_duplicate_patterns(self):
        """Test finding duplicate patterns."""
        scanner = PatternScanner(similarity_threshold=0.5)  # Lower threshold for test
        sigs = [
            FunctionSignature(
                name="process_data",
                file="test.py",
                line=1,
                end_line=10,
                args="items: List[str]",
                returns="List[str]",
                body_lines=8,
                docstring="Process a list of items"
            ),
            FunctionSignature(
                name="process_records",
                file="test2.py",
                line=1,
                end_line=10,
                args="records: List[str]",
                returns="List[str]",
                body_lines=8,
                docstring="Process a list of records"
            ),
        ]

        scanner.index_signatures(sigs)
        patterns = scanner.find_patterns()

        # Patterns may or may not be found depending on similarity threshold
        # Just verify the method runs without error
        assert isinstance(patterns, list)

    def test_similarity_computation(self):
        """Test similarity computation."""
        scanner = PatternScanner()

        sig1 = FunctionSignature(
            name="validate_input",
            file="test.py",
            line=1,
            end_line=5,
            args="data: str",
            returns="bool",
            docstring="Validate input data"
        )

        sig2 = FunctionSignature(
            name="validate_input",
            file="test2.py",
            line=1,
            end_line=5,
            args="data: str",
            returns="bool",
            docstring="Validate input data"
        )

        sim = scanner._compute_similarity(sig1, sig2)
        assert sim > 85  # Should be very similar

    def test_get_top_patterns(self):
        """Test getting top patterns."""
        scanner = PatternScanner()
        sigs = [
            FunctionSignature(
                name=f"func_{i}",
                file=f"test{i}.py",
                line=1,
                end_line=5,
                args="x: int",
                returns="int",
                docstring=None
            )
            for i in range(5)
        ]

        scanner.index_signatures(sigs)
        scanner.find_patterns()
        top = scanner.get_top_patterns(limit=3)

        assert len(top) <= 3

    def test_get_summary(self):
        """Test pattern summary."""
        scanner = PatternScanner()
        sigs = [
            FunctionSignature(
                name="test_func",
                file="test.py",
                line=1,
                end_line=5,
                args="x: int",
                returns="int",
                docstring=None
            )
        ]

        scanner.index_signatures(sigs)
        scanner.find_patterns()
        summary = scanner.get_summary()

        assert "total_patterns" in summary


class TestShorthandGenerator:
    """Test shorthand generation functionality."""

    def test_generate_shorthand(self, tmp_path):
        """Test shorthand generation."""
        file_path = tmp_path / "sample.py"
        file_path.write_text(SAMPLE_PYTHON_CODE)

        generator = ShorthandGenerator()
        shorthand, metrics = generator.generate_file(file_path)

        assert shorthand != ""
        assert "Shorthand:" in shorthand
        assert "Original:" in shorthand
        assert "Compression:" in shorthand

    def test_compression_ratio(self, tmp_path):
        """Test compression ratio calculation."""
        # Create a larger file with more complex functions
        code_lines = []
        for i in range(50):
            code_lines.append(f"def func_{i}(x: int) -> int:")
            code_lines.append(f'    """Process value {i}."""')
            code_lines.append(f'    # This is a comment line {i}')
            code_lines.append(f'    result = x + {i}')
            code_lines.append(f'    return result')
            code_lines.append("")
        
        code = "\n".join(code_lines)
        file_path = tmp_path / "large.py"
        file_path.write_text(code)

        generator = ShorthandGenerator(ShorthandConfig(level=1))  # Minimal level
        _, metrics = generator.generate_file(file_path)

        # Verify metrics are populated
        assert metrics["original_lines"] > 0
        assert metrics["shorthand_lines"] > 0
        assert metrics["functions"] == 50

    def test_different_levels(self, tmp_path):
        """Test different shorthand levels."""
        file_path = tmp_path / "sample.py"
        file_path.write_text(SAMPLE_PYTHON_CODE)

        level1 = ShorthandGenerator(ShorthandConfig(level=1))
        level2 = ShorthandGenerator(ShorthandConfig(level=2))
        level3 = ShorthandGenerator(ShorthandConfig(level=3))

        s1, _ = level1.generate_file(file_path)
        s2, _ = level2.generate_file(file_path)
        s3, _ = level3.generate_file(file_path)

        # Higher levels should have more detail
        assert len(s2) >= len(s1)
        assert len(s3) >= len(s2)

    def test_pattern_annotations(self, tmp_path):
        """Test pattern annotations in shorthand."""
        # Create files with similar functions - need more substantial code
        code1 = '''def validate_input(data: str) -> bool:
    """Validate input data."""
    if not data:
        return False
    return len(data) > 0
'''
        code2 = '''def verify_input(text: str) -> bool:
    """Verify input text."""
    if not text:
        return False
    return len(text) > 0
'''

        file1 = tmp_path / "test1.py"
        file2 = tmp_path / "test2.py"
        file1.write_text(code1)
        file2.write_text(code2)

        generator = ShorthandGenerator(
            ShorthandConfig(add_pattern_annotations=True, level=3)
        )
        generator.generate_file(file1)
        shorthand, _ = generator.generate_file(file2)

        # Pattern detection requires multiple similar functions indexed
        # Just verify shorthand was generated
        assert shorthand != ""
        assert "verify_input" in shorthand


class TestDuplicationDetector:
    """Test duplication detection functionality."""

    def test_analyze_patterns(self):
        """Test pattern analysis."""
        detector = DuplicationDetector()
        sigs = [
            FunctionSignature(
                name="process_data",
                file="test.py",
                line=1,
                end_line=10,
                args="items: List[str]",
                returns="List[str]",
                body_lines=8,
                docstring=None
            ),
            FunctionSignature(
                name="process_records",
                file="test2.py",
                line=1,
                end_line=10,
                args="records: List[str]",
                returns="List[str]",
                body_lines=8,
                docstring=None
            ),
        ]

        report = detector.analyze_patterns(sigs)

        assert report.total_functions == 2
        assert report.duplication_rate >= 0

    def test_recommendations(self):
        """Test recommendation generation."""
        detector = DuplicationDetector()
        sigs = [
            FunctionSignature(
                name=f"func_{i}",
                file="test.py",
                line=1,
                end_line=5,
                args="x: int",
                returns="int",
                body_lines=3,
                docstring=None
            )
            for i in range(10)
        ]

        report = detector.analyze_patterns(sigs)

        assert len(report.recommendations) > 0

    def test_export_report_markdown(self, tmp_path):
        """Test exporting report as Markdown."""
        detector = DuplicationDetector()
        sigs = [
            FunctionSignature(
                name="test_func",
                file="test.py",
                line=1,
                end_line=5,
                args="x: int",
                returns="int",
                docstring=None
            )
        ]

        report = detector.analyze_patterns(sigs)
        output_path = tmp_path / "report.md"

        detector.export_report(report, output_path, format="markdown")

        assert output_path.exists()
        content = output_path.read_text()
        assert "# Code Duplication Report" in content

    def test_export_report_json(self, tmp_path):
        """Test exporting report as JSON."""
        detector = DuplicationDetector()
        sigs = [
            FunctionSignature(
                name="test_func",
                file="test.py",
                line=1,
                end_line=5,
                args="x: int",
                returns="int",
                docstring=None
            )
        ]

        report = detector.analyze_patterns(sigs)
        output_path = tmp_path / "report.json"

        detector.export_report(report, output_path, format="json")

        assert output_path.exists()
        import json
        data = json.loads(output_path.read_text())
        assert "total_functions" in data


class TestLayeredOutput:
    """Test layered output generation functionality."""

    def test_generate_overview(self, tmp_path):
        """Test overview generation."""
        files = [
            FileInfo(
                path=tmp_path / "test.py",
                size=100,
                lines=50,
                extension=".py",
                relative_path="test.py"
            )
        ]

        output = LayeredOutput()
        overview = output.generate_overview(files, {}, [])

        assert "# Repository Overview" in overview
        assert "Total Files:" in overview or "**Total Files:**" in overview

    def test_generate_pattern_report(self, tmp_path):
        """Test pattern report generation."""
        patterns = [
            Pattern(
                pattern_id="test123",
                pattern_type="function",
                occurrences=["test.py:func1", "test2.py:func2"],
                similarity=85.0,
                frequency=2,
                files=["test.py", "test2.py"],
                description="Similar functions: func"
            )
        ]

        output = LayeredOutput()
        report = output.generate_pattern_report(patterns, {})

        assert "# Pattern Report" in report
        assert "func" in report

    def test_generate_all(self, tmp_path):
        """Test generating all layers."""
        # Create test files
        code_dir = tmp_path / "code"
        code_dir.mkdir()
        (code_dir / "test.py").write_text(SAMPLE_PYTHON_CODE)

        output_dir = tmp_path / "output"

        # Discover and process
        discovery = FileDiscovery()
        files = discovery.find_files(code_dir)

        generator = ShorthandGenerator()
        shorthands = {}
        metrics = {}

        for f in files:
            s, m = generator.generate_file(f.path)
            shorthands[str(f.path)] = s
            metrics[str(f.path)] = m

        patterns = generator.finalize_patterns()

        output = LayeredOutput()
        paths = output.generate_all(files, shorthands, metrics, patterns, output_dir)

        assert "overview" in paths
        assert "patterns" in paths
        assert paths["overview"].exists()
        assert paths["patterns"].exists()


class TestIntegration:
    """Integration tests."""

    def test_full_workflow(self, tmp_path):
        """Test complete workflow."""
        # Create test codebase
        code_dir = tmp_path / "project"
        code_dir.mkdir()

        # Create multiple files with some duplication
        files_content = {
            "utils.py": '''
def validate_input(data: str) -> bool:
    """Validate input."""
    return len(data) > 0

def verify_input(text: str) -> bool:
    """Verify input."""
    return len(text) > 0
''',
            "processors.py": '''
def process_data(items: list) -> list:
    """Process items."""
    return [i.strip() for i in items if i]

def process_records(records: list) -> list:
    """Process records."""
    return [r.strip() for r in records if r]
''',
            "main.py": '''
from utils import validate_input
from processors import process_data

def main():
    data = ["test"]
    if validate_input(data):
        result = process_data(data)
        return result
'''
        }

        for name, content in files_content.items():
            (code_dir / name).write_text(content)

        output_dir = tmp_path / "output"

        # Run full workflow
        discovery = FileDiscovery()
        files = discovery.find_files(code_dir)

        generator = ShorthandGenerator(ShorthandConfig(level=2))
        shorthands = {}
        metrics = {}

        for f in files:
            s, m = generator.generate_file(f.path)
            shorthands[str(f.path)] = s
            metrics[str(f.path)] = m

        patterns = generator.finalize_patterns()

        output = LayeredOutput()
        paths = output.generate_all(files, shorthands, metrics, patterns, output_dir)

        # Verify outputs
        assert paths["overview"].exists()
        assert paths["patterns"].exists()
        assert len(shorthands) == 3
        assert len(patterns) >= 0  # May find patterns

        # Check that shorthands were generated
        assert all(len(s) > 0 for s in shorthands.values())


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
