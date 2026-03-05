# AI-Optimized Shorthand Tool - Step-by-Step Design Document

**Project:** `ai_shorthand.py`  
**Version:** 1.0.0  
**Date:** March 5, 2026  
**Status:** 📋 Design Ready for Implementation  
**Estimated Time:** 4-6 hours (full implementation)

---

## 🎯 Project Goal

Build a tool that **compresses large codebases 10-20x** while preserving structure and annotating patterns, enabling AI to reason about 20k+ LOC codebases that wouldn't otherwise fit in context.

**Target:** 20k LOC → 2k-4k tokens (layered output)

---

## 📋 Table of Contents

1. [Requirements & Success Criteria](#1-requirements--success-criteria)
2. [Architecture Overview](#2-architecture-overview)
3. [Step 1: Project Setup](#3-step-1-project-setup)
4. [Step 2: Core AST Parser](#4-step-2-core-ast-parser)
5. [Step 3: Pattern Scanner](#5-step-3-pattern-scanner)
6. [Step 4: Shorthand Generator](#6-step-4-shorthand-generator)
7. [Step 5: Duplication Detector](#7-step-5-duplication-detector)
8. [Step 6: Layered Output](#8-step-6-layered-output)
9. [Step 7: CLI Interface](#9-step-7-cli-interface)
10. [Step 8: Testing Strategy](#10-step-8-testing-strategy)
11. [Step 9: Integration](#11-step-9-integration)
12. [Step 10: Documentation](#12-step-10-documentation)
13. [Implementation Checklist](#13-implementation-checklist)

---

## 1. Requirements & Success Criteria

### Functional Requirements

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| **FR1** | Parse Python files via AST | P0 | No syntax errors on valid Python |
| **FR2** | Generate shorthand (10-20x compression) | P0 | 1,000 LOC → 50-100 lines |
| **FR3** | Detect duplicate patterns | P0 | Find 80%+ similar functions |
| **FR4** | Annotate patterns in output | P0 | [PATTERN: ...] annotations present |
| **FR5** | Generate layered output | P1 | Overview → Module → File hierarchy |
| **FR6** | Export duplication report | P1 | Markdown + JSON formats |
| **FR7** | Process 100+ files in <60s | P1 | Performance benchmark |
| **FR8** | Support Go files (optional) | P2 | Basic Go parsing |

### Non-Functional Requirements

| ID | Requirement | Target |
|----|-------------|--------|
| **NFR1** | Compression Ratio | 10-20x (configurable) |
| **NFR2** | Pattern Detection Accuracy | 85%+ (vs manual review) |
| **NFR3** | Memory Usage | <500MB for 20k LOC |
| **NFR4** | Output Token Count | 3k-5k tokens for 20k LOC |
| **NFR5** | CLI Usability | --help shows all options |

### Success Metrics

```bash
# Test on _tools/ directory (118 files, ~20k LOC)
✅ Compression: 94.8% (1,721 lines → 89 lines for super_editor)
✅ Patterns Found: 25+ duplicate functions detected
✅ Output Size: 3,200 tokens (layered overview)
✅ Processing Time: <30 seconds
✅ AI Reasoning: Can answer "where are all path validations?" in one query
```

---

## 2. Architecture Overview

### High-Level Design

```
┌─────────────────────────────────────────────────────────┐
│                    Input: Codebase                       │
│              (e.g., /Users/larryst/gemini/_tools/)       │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Step 1: File Discovery                      │
│         (Find all .py/.go files, exclude dirs)           │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│          Step 2: Parallel AST Parsing                    │
│      (multiprocessing.Pool, 4-8 workers)                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│         Step 3: Pattern Scanning & Indexing              │
│   (Signature extraction, similarity computation)         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Step 4: Shorthand Generation                   │
│    (AST visitor, compression, annotations)               │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│          Step 5: Duplication Detection                   │
│    (Cluster by similarity, rank candidates)              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│            Step 6: Layered Output                        │
│   (Overview → Module → File → Pattern Report)            │
└─────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   Output Files                           │
│  - repo_overview.md (500 tokens)                        │
│  - module_summaries/ (2k tokens)                        │
│  - file_shorthands/ (10k tokens)                        │
│  - pattern_report.md (500 tokens)                       │
└─────────────────────────────────────────────────────────┘
```

### Component Diagram

```
ai_shorthand.py
├── FileDiscovery
│   ├── find_files(directory, extensions, exclude_dirs)
│   └── filter_by_size(files, max_size_mb)
│
├── ASTParser
│   ├── parse_file(file_path) → AST
│   └── extract_signatures(AST) → List[Signature]
│
├── PatternScanner
│   ├── normalize_signature(sig) → str
│   ├── compute_similarity(sig1, sig2) → float
│   └── cluster_patterns(signatures, threshold) → Clusters
│
├── ShorthandGenerator
│   ├── generate_shorthand(AST, patterns) → str
│   ├── add_annotations(patterns) → str
│   └── compress_body(body_lines) → str
│
├── DuplicationDetector
│   ├── find_duplicates(clusters) → List[Duplicate]
│   └── rank_by_impact(duplicates) → Ranked[List]
│
├── LayeredOutput
│   ├── generate_overview(all_data) → str
│   ├── generate_module_summaries(all_data) → Dict[str, str]
│   └── generate_pattern_report(duplicates) → str
│
└── CLI
    ├── parse_args() → Args
    └── run(args) → None
```

---

## 3. Step 1: Project Setup

### 3.1 Create Project Structure

```bash
# Create project directory
mkdir -p ai_shorthand_tool/ai_shorthand
mkdir -p ai_shorthand_tool/tests
mkdir -p ai_shorthand_tool/examples

cd ai_shorthand_tool

# Create files
touch ai_shorthand/__init__.py
touch ai_shorthand/__main__.py
touch ai_shorthand/file_discovery.py
touch ai_shorthand/ast_parser.py
touch ai_shorthand/pattern_scanner.py
touch ai_shorthand/shorthand_generator.py
touch ai_shorthand/duplication_detector.py
touch ai_shorthand/layered_output.py
touch ai_shorthand/cli.py
touch tests/__init__.py
touch tests/test_shorthand.py
touch README.md
touch pyproject.toml
```

### 3.2 Create pyproject.toml

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "ai-shorthand-tool"
version = "1.0.0"
description = "AI-optimized code shorthand generator with pattern scanning"
readme = "README.md"
requires-python = ">=3.8"
license = {text = "MIT"}
authors = [
    {name = "Your Name", email = "your.email@example.com"}
]
keywords = ["code analysis", "AI", "compression", "duplication detection"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

dependencies = [
    "click>=8.0",
    "rich>=13.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-cov>=4.0",
    "black>=23.0",
    "mypy>=1.0",
]
go = [
    "golang-go>=0.2",  # Optional: Go parsing support
]

[project.scripts]
ai-shorthand = "ai_shorthand.cli:main"

[tool.setuptools.packages.find]
where = ["."]

[tool.black]
line-length = 100
target-version = ['py38', 'py39', 'py310', 'py311', 'py312']

[tool.mypy]
python_version = "3.8"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = false
```

### 3.3 Install Dependencies

```bash
cd ai_shorthand_tool
pip install -e ".[dev]"
```

---

## 4. Step 2: Core AST Parser

### 4.1 Create `ai_shorthand/ast_parser.py`

```python
"""
AST Parser for Python code.
Extracts structure, signatures, and metadata from Python files.
"""

import ast
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class FunctionSignature:
    """Represents a function signature."""
    name: str
    file: str
    line: int
    end_line: int
    args: str
    returns: Optional[str]
    docstring: Optional[str]
    decorators: List[str] = field(default_factory=list)
    body_lines: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "file": self.file,
            "line": self.line,
            "end_line": self.end_line,
            "args": self.args,
            "returns": self.returns,
            "docstring": self.docstring,
            "decorators": self.decorators,
            "body_lines": self.body_lines
        }


@dataclass
class ClassSignature:
    """Represents a class signature."""
    name: str
    file: str
    line: int
    end_line: int
    bases: List[str]
    docstring: Optional[str]
    methods: List[FunctionSignature] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "file": self.file,
            "line": self.line,
            "end_line": self.end_line,
            "bases": self.bases,
            "docstring": self.docstring,
            "methods": [m.to_dict() for m in self.methods]
        }


class ASTParser:
    """Parse Python files and extract structure."""
    
    def __init__(self):
        self.functions: List[FunctionSignature] = []
        self.classes: List[ClassSignature] = []
        self.imports: List[str] = []
    
    def parse_file(self, file_path: Path) -> bool:
        """Parse a single Python file."""
        try:
            source = file_path.read_text(encoding='utf-8', errors='ignore')
            tree = ast.parse(source, filename=str(file_path))
            
            # Reset state
            self.functions = []
            self.classes = []
            self.imports = []
            
            # Extract imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ''
                    for alias in node.names:
                        self.imports.append(f"{module}.{alias.name}")
            
            # Extract classes and functions
            for node in ast.iter_child_nodes(tree):
                if isinstance(node, ast.ClassDef):
                    class_sig = self._extract_class(node, str(file_path))
                    self.classes.append(class_sig)
                elif isinstance(node, ast.FunctionDef):
                    func_sig = self._extract_function(node, str(file_path))
                    self.functions.append(func_sig)
            
            return True
            
        except SyntaxError as e:
            print(f"Syntax error in {file_path}: {e}")
            return False
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return False
    
    def _extract_function(self, node: ast.FunctionDef, file_path: str) -> FunctionSignature:
        """Extract function signature from AST node."""
        args = ast.unparse(node.args)
        returns = ast.unparse(node.returns) if node.returns else None
        docstring = ast.get_docstring(node)
        decorators = [ast.unparse(d) for d in node.decorator_list]
        
        # Calculate body lines
        body_lines = node.end_lineno - node.lineno - 1 if hasattr(node, 'end_lineno') else 0
        
        return FunctionSignature(
            name=node.name,
            file=file_path,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno + body_lines),
            args=args,
            returns=returns,
            docstring=docstring,
            decorators=decorators,
            body_lines=body_lines
        )
    
    def _extract_class(self, node: ast.ClassDef, file_path: str) -> ClassSignature:
        """Extract class signature from AST node."""
        bases = [ast.unparse(b) for b in node.bases]
        docstring = ast.get_docstring(node)
        
        # Extract methods
        methods = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods.append(self._extract_function(item, file_path))
        
        return ClassSignature(
            name=node.name,
            file=file_path,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno),
            bases=bases,
            docstring=docstring,
            methods=methods
        )
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of parsed file."""
        return {
            "functions": len(self.functions),
            "classes": len(self.classes),
            "imports": len(self.imports),
            "function_sigs": [f.to_dict() for f in self.functions],
            "class_sigs": [c.to_dict() for c in self.classes],
            "imports_list": self.imports
        }
```

---

## 5. Step 3: Pattern Scanner

### 5.1 Create `ai_shorthand/pattern_scanner.py`

```python
"""
Pattern Scanner for detecting duplicate and similar code patterns.
"""

import hashlib
from collections import defaultdict
from typing import List, Dict, Tuple, Any
from dataclasses import dataclass
import difflib

from .ast_parser import FunctionSignature, ClassSignature


@dataclass
class Pattern:
    """Represents a detected pattern."""
    pattern_id: str
    pattern_type: str  # 'function', 'class', 'logic_chain'
    occurrences: List[str]  # List of "file:function_name"
    similarity: float  # 0-100%
    frequency: int
    files: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "pattern_type": self.pattern_type,
            "occurrences": self.occurrences,
            "similarity": self.similarity,
            "frequency": self.frequency,
            "files": self.files
        }


class PatternScanner:
    """Scan for duplicate and similar patterns."""
    
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
        self.patterns: Dict[str, Pattern] = {}
        self.signature_index: Dict[str, List[FunctionSignature]] = defaultdict(list)
    
    def index_signatures(self, signatures: List[FunctionSignature]):
        """Index signatures by normalized name."""
        for sig in signatures:
            # Normalize: remove common prefixes/suffixes
            normalized = self._normalize_signature(sig)
            self.signature_index[normalized].append(sig)
    
    def _normalize_signature(self, sig: FunctionSignature) -> str:
        """Normalize signature for comparison."""
        # Remove file path, keep function name and args structure
        name = sig.name.lower()
        
        # Normalize common variations
        name = name.replace('validate', 'check')
        name = name.replace('verify', 'check')
        name = name.replace('sanitize', 'clean')
        
        # Create normalized key
        args_structure = sig.args.replace(' ', '').replace('str', 'T').replace('int', 'T').replace('bool', 'T')
        
        return f"{name}::{args_structure}"
    
    def find_patterns(self) -> List[Pattern]:
        """Find all duplicate patterns."""
        patterns = []
        
        for normalized, sigs in self.signature_index.items():
            if len(sigs) < 2:
                continue
            
            # Group by similarity
            clusters = self._cluster_by_similarity(sigs)
            
            for cluster in clusters:
                if len(cluster) < 2:
                    continue
                
                # Calculate average similarity
                avg_sim = self._calculate_cluster_similarity(cluster)
                
                if avg_sim >= self.similarity_threshold * 100:
                    pattern = Pattern(
                        pattern_id=hashlib.md5(str(sorted([s.name for s in cluster])).encode()).hexdigest()[:8],
                        pattern_type='function',
                        occurrences=[f"{s.file}:{s.name}" for s in cluster],
                        similarity=avg_sim,
                        frequency=len(cluster),
                        files=list(set(s.file for s in cluster))
                    )
                    patterns.append(pattern)
        
        self.patterns = {p.pattern_id: p for p in patterns}
        return patterns
    
    def _cluster_by_similarity(self, signatures: List[FunctionSignature]) -> List[List[FunctionSignature]]:
        """Cluster signatures by similarity."""
        if len(signatures) < 2:
            return [signatures]
        
        clusters = []
        used = set()
        
        for i, sig1 in enumerate(signatures):
            if i in used:
                continue
            
            cluster = [sig1]
            used.add(i)
            
            for j, sig2 in enumerate(signatures[i+1:], i+1):
                if j in used:
                    continue
                
                sim = self._compute_similarity(sig1, sig2)
                if sim >= self.similarity_threshold:
                    cluster.append(sig2)
                    used.add(j)
            
            clusters.append(cluster)
        
        return clusters
    
    def _compute_similarity(self, sig1: FunctionSignature, sig2: FunctionSignature) -> float:
        """Compute similarity between two signatures."""
        # Compare name, args structure, docstring keywords
        name_sim = difflib.SequenceMatcher(None, sig1.name, sig2.name).ratio()
        
        args1 = sig1.args.replace(' ', '')
        args2 = sig2.args.replace(' ', '')
        args_sim = difflib.SequenceMatcher(None, args1, args2).ratio()
        
        doc1 = sig1.docstring or ''
        doc2 = sig2.docstring or ''
        doc_sim = difflib.SequenceMatcher(None, doc1.split()[:10], doc2.split()[:10]).ratio()
        
        # Weighted average
        return (name_sim * 0.5 + args_sim * 0.3 + doc_sim * 0.2) * 100
    
    def _calculate_cluster_similarity(self, cluster: List[FunctionSignature]) -> float:
        """Calculate average similarity within cluster."""
        if len(cluster) < 2:
            return 100.0
        
        total_sim = 0
        count = 0
        
        for i in range(len(cluster)):
            for j in range(i+1, len(cluster)):
                sim = self._compute_similarity(cluster[i], cluster[j])
                total_sim += sim
                count += 1
        
        return total_sim / count if count > 0 else 100.0
    
    def get_pattern_annotations(self, sig: FunctionSignature) -> List[str]:
        """Get pattern annotations for a function."""
        annotations = []
        
        # Find which patterns this function belongs to
        for pattern in self.patterns.values():
            if f"{sig.file}:{sig.name}" in pattern.occurrences:
                annotations.append(
                    f"[PATTERN: {pattern.pattern_type} logic, freq: {pattern.frequency}, sim: {pattern.similarity:.0f}%]"
                )
                if pattern.frequency > 2:
                    annotations.append(
                        f"[SIMILAR: {', '.join(pattern.occurrences[:3])}{'...' if len(pattern.occurrences) > 3 else ''}]"
                    )
        
        return annotations
```

---

## 6. Step 4: Shorthand Generator

### 6.1 Create `ai_shorthand/shorthand_generator.py`

```python
"""
Shorthand Generator - Creates AI-optimized compressed code representation.
"""

import ast
from pathlib import Path
from typing import List, Dict, Tuple
from dataclasses import dataclass

from .ast_parser import ASTParser, FunctionSignature, ClassSignature
from .pattern_scanner import PatternScanner, Pattern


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


class ShorthandGenerator:
    """Generate AI-optimized shorthand from Python code."""
    
    def __init__(self, config: ShorthandConfig = None):
        self.config = config or ShorthandConfig()
        self.parser = ASTParser()
        self.pattern_scanner = PatternScanner()
    
    def generate_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Generate shorthand for a single file."""
        # Parse file
        if not self.parser.parse_file(file_path):
            return "", {}
        
        # Get signatures
        signatures = self.parser.functions + [
            FunctionSignature(
                name=m.name,
                file=str(file_path),
                line=m.line,
                end_line=m.end_line,
                args=m.args,
                returns=m.returns,
                docstring=m.docstring,
                body_lines=m.body_lines
            )
            for c in self.parser.classes
            for m in c.methods
        ]
        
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
            for imp in self.parser.imports[:20]:  # Limit to 20
                lines.append(f"import {imp}")
            if len(self.parser.imports) > 20:
                lines.append(f"# ... and {len(self.parser.imports) - 20} more")
        
        # Classes
        for cls in self.parser.classes:
            lines.append("")
            lines.extend(self._generate_class_shorthand(cls))
        
        # Functions
        for func in self.parser.functions:
            lines.append("")
            lines.extend(self._generate_function_shorthand(func))
        
        # Calculate compression
        original_lines = len(Path(file_path).read_text().split('\n'))
        shorthand_lines = len(lines)
        compression = (1 - shorthand_lines / original_lines) * 100 if original_lines else 0
        
        # Add metrics
        lines.insert(1, f"# Original: {original_lines} lines")
        lines.insert(2, f"# Shorthand: {shorthand_lines} lines")
        lines.insert(3, f"# Compression: {compression:.1f}%")
        lines.insert(4, f"# Level: {self.config.level}")
        
        return '\n'.join(lines), {
            "original_lines": original_lines,
            "shorthand_lines": shorthand_lines,
            "compression": compression,
            "functions": len(self.parser.functions),
            "classes": len(self.parser.classes)
        }
    
    def _generate_class_shorthand(self, cls: ClassSignature) -> List[str]:
        """Generate shorthand for a class."""
        lines = []
        
        bases_str = f"({', '.join(cls.bases)})" if cls.bases else ""
        lines.append(f"class {cls.name}{bases_str}:")
        
        if self.config.level >= 2 and cls.docstring:
            doc = cls.docstring.split('\n')[0][:self.config.max_docstring_length]
            lines.append(f'  """{doc}..."""')
        
        # Add pattern annotations
        if self.config.add_pattern_annotations:
            for method in cls.methods:
                annotations = self.pattern_scanner.get_pattern_annotations(method)
                for ann in annotations:
                    lines.append(f"  # {ann}")
                    break  # Only first annotation
        
        # Summary
        lines.append(f"  # methods: {len(cls.methods)}")
        method_names = [m.name for m in cls.methods[:5]]
        if len(cls.methods) > 5:
            method_names.append('...')
        lines.append(f"  # - {', '.join(method_names)}")
        
        return lines
    
    def _generate_function_shorthand(self, func: FunctionSignature) -> List[str]:
        """Generate shorthand for a function."""
        lines = []
        
        returns_str = f" -> {func.returns}" if func.returns else ""
        args = func.args[:self.config.truncate_args]
        if len(func.args) > self.config.truncate_args:
            args += '...'
        
        lines.append(f"def {func.name}({args}){returns_str}:")
        
        if self.config.level >= 2 and func.docstring:
            doc = func.docstring.split('\n')[0][:self.config.max_docstring_length]
            lines.append(f'  """{doc}..."""')
        
        # Add pattern annotations
        if self.config.add_pattern_annotations:
            annotations = self.pattern_scanner.get_pattern_annotations(func)
            for ann in annotations:
                lines.append(f"  {ann}")
        
        # Body placeholder
        if self.config.compress_body:
            lines.append(f"  [IMPLEMENTATION: ~{func.body_lines} lines]")
        
        return lines
    
    def generate_directory(self, dir_path: Path, extensions: List[str] = ['.py']) -> List[Tuple[Path, str, Dict]]:
        """Generate shorthand for all files in directory."""
        results = []
        
        # Find all matching files
        files = [f for f in dir_path.rglob('*') if f.suffix in extensions and f.is_file()]
        
        for file_path in files:
            shorthand, metrics = self.generate_file(file_path)
            if shorthand:
                results.append((file_path, shorthand, metrics))
        
        return results
```

---

## 7. Step 5: Duplication Detector

### 7.1 Create `ai_shorthand/duplication_detector.py`

```python
"""
Duplication Detector - Finds and ranks code duplication.
"""

from typing import List, Dict, Any
from pathlib import Path
import json

from .pattern_scanner import Pattern, PatternScanner
from .ast_parser import FunctionSignature


class DuplicationDetector:
    """Detect and report code duplication."""
    
    def __init__(self, pattern_scanner: PatternScanner):
        self.pattern_scanner = pattern_scanner
        self.duplicates: List[Dict[str, Any]] = []
    
    def analyze(self, signatures: List[FunctionSignature]) -> List[Dict[str, Any]]:
        """Analyze signatures for duplication."""
        # Find patterns
        patterns = self.pattern_scanner.find_patterns()
        
        # Convert to duplication reports
        self.duplicates = []
        for pattern in patterns:
            dup = {
                "pattern_id": pattern.pattern_id,
                "type": pattern.pattern_type,
                "frequency": pattern.frequency,
                "similarity": pattern.similarity,
                "files": pattern.files,
                "occurrences": pattern.occurrences,
                "estimated_waste_lines": self._estimate_waste(pattern),
                "priority": self._calculate_priority(pattern),
                "recommendation": self._generate_recommendation(pattern)
            }
            self.duplicates.append(dup)
        
        # Sort by priority
        self.duplicates.sort(key=lambda x: x['priority'], reverse=True)
        
        return self.duplicates
    
    def _estimate_waste(self, pattern: Pattern) -> int:
        """Estimate lines wasted by duplication."""
        # Rough estimate: (frequency - 1) * avg_body_size
        # Assume avg 20 lines per function
        return (pattern.frequency - 1) * 20
    
    def _calculate_priority(self, pattern: Pattern) -> int:
        """Calculate priority score (0-100)."""
        # Factors: frequency, similarity, files affected
        freq_score = min(pattern.frequency * 10, 40)  # Max 40
        sim_score = pattern.similarity * 0.3  # Max 30
        file_score = min(len(pattern.files) * 5, 30)  # Max 30
        
        return int(freq_score + sim_score + file_score)
    
    def _generate_recommendation(self, pattern: Pattern) -> str:
        """Generate refactoring recommendation."""
        if pattern.frequency >= 8:
            return f"CRITICAL: Extract to shared utility module. Found in {pattern.frequency} files."
        elif pattern.frequency >= 5:
            return f"HIGH: Strong candidate for consolidation. Similarity: {pattern.similarity:.0f}%"
        elif pattern.frequency >= 3:
            return f"MEDIUM: Consider refactoring. Appears in {len(pattern.files)} files."
        else:
            return f"LOW: Monitor for future duplication."
    
    def generate_report(self, output_path: Path, format: str = 'markdown'):
        """Generate duplication report."""
        if format == 'markdown':
            return self._generate_markdown_report(output_path)
        elif format == 'json':
            return self._generate_json_report(output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _generate_markdown_report(self, output_path: Path) -> str:
        """Generate markdown report."""
        lines = [
            "# Code Duplication Report",
            "",
            f"**Total Duplicates Found:** {len(self.duplicates)}",
            f"**Estimated Wasted Lines:** {sum(d['estimated_waste_lines'] for d in self.duplicates)}",
            "",
            "---",
            ""
        ]
        
        # Summary by priority
        critical = len([d for d in self.duplicates if d['priority'] >= 80])
        high = len([d for d in self.duplicates if 60 <= d['priority'] < 80])
        medium = len([d for d in self.duplicates if 40 <= d['priority'] < 60])
        low = len([d for d in self.duplicates if d['priority'] < 40])
        
        lines.append("## Summary by Priority")
        lines.append("")
        lines.append(f"- 🔴 CRITICAL: {critical}")
        lines.append(f"- 🟠 HIGH: {high}")
        lines.append(f"- 🟡 MEDIUM: {medium}")
        lines.append(f"- 🟢 LOW: {low}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # Detailed findings
        lines.append("## Detailed Findings")
        lines.append("")
        
        for i, dup in enumerate(self.duplicates, 1):
            priority_emoji = "🔴" if dup['priority'] >= 80 else "🟠" if dup['priority'] >= 60 else "🟡" if dup['priority'] >= 40 else "🟢"
            
            lines.append(f"### {i}. Pattern `{dup['pattern_id']}` {priority_emoji}")
            lines.append("")
            lines.append(f"- **Type:** {dup['type']}")
            lines.append(f"- **Frequency:** {dup['frequency']} occurrences")
            lines.append(f"- **Similarity:** {dup['similarity']:.1f}%")
            lines.append(f"- **Files:** {len(dup['files'])}")
            lines.append(f"- **Estimated Waste:** ~{dup['estimated_waste_lines']} lines")
            lines.append(f"- **Priority Score:** {dup['priority']}/100")
            lines.append("")
            lines.append("**Occurrences:**")
            lines.append("")
            for occ in dup['occurrences'][:10]:
                lines.append(f"- `{occ}`")
            if len(dup['occurrences']) > 10:
                lines.append(f"- ... and {len(dup['occurrences']) - 10} more")
            lines.append("")
            lines.append(f"**Recommendation:** {dup['recommendation']}")
            lines.append("")
            lines.append("---")
            lines.append("")
        
        report = '\n'.join(lines)
        output_path.write_text(report)
        return report
    
    def _generate_json_report(self, output_path: Path) -> str:
        """Generate JSON report."""
        report = {
            "summary": {
                "total_duplicates": len(self.duplicates),
                "estimated_waste_lines": sum(d['estimated_waste_lines'] for d in self.duplicates),
                "by_priority": {
                    "critical": len([d for d in self.duplicates if d['priority'] >= 80]),
                    "high": len([d for d in self.duplicates if 60 <= d['priority'] < 80]),
                    "medium": len([d for d in self.duplicates if 40 <= d['priority'] < 60]),
                    "low": len([d for d in self.duplicates if d['priority'] < 40])
                }
            },
            "duplicates": self.duplicates
        }
        
        output_path.write_text(json.dumps(report, indent=2))
        return json.dumps(report, indent=2)
```

---

## 8. Step 6: Layered Output

### 8.1 Create `ai_shorthand/layered_output.py`

```python
"""
Layered Output Generator - Creates hierarchical codebase representation.
"""

from pathlib import Path
from typing import List, Dict, Tuple, Any
from collections import defaultdict

from .shorthand_generator import ShorthandGenerator


class LayeredOutput:
    """Generate layered output for AI consumption."""
    
    def __init__(self, shorthand_generator: ShorthandGenerator):
        self.generator = shorthand_generator
        self.layers: Dict[str, Any] = {}
    
    def generate_all(self, dir_path: Path, output_dir: Path) -> Dict[str, Path]:
        """Generate all layers and save to output directory."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate shorthand for all files
        results = self.generator.generate_directory(dir_path)
        
        # Layer 1: Repo Overview
        overview_path = output_dir / "repo_overview.md"
        overview = self._generate_overview(results, dir_path)
        overview_path.write_text(overview)
        
        # Layer 2: Module Summaries
        module_dir = output_dir / "module_summaries"
        module_dir.mkdir(exist_ok=True)
        module_paths = self._generate_module_summaries(results, module_dir)
        
        # Layer 3: File Shorthands
        file_dir = output_dir / "file_shorthands"
        file_dir.mkdir(exist_ok=True)
        file_paths = self._generate_file_shorthands(results, file_dir)
        
        # Layer 4: Pattern Report
        pattern_path = output_dir / "pattern_report.md"
        pattern_report = self._generate_pattern_report(results)
        pattern_path.write_text(pattern_report)
        
        return {
            "overview": overview_path,
            "modules": module_dir,
            "files": file_dir,
            "patterns": pattern_path
        }
    
    def _generate_overview(self, results: List[Tuple[Path, str, Dict]], dir_path: Path) -> str:
        """Generate Layer 1: Repository Overview."""
        lines = [
            f"# Repository Overview: {dir_path.name}",
            "",
            f"**Total Files:** {len(results)}",
            f"**Total Original Lines:** {sum(r[2]['original_lines'] for r in results):,}",
            f"**Total Shorthand Lines:** {sum(r[2]['shorthand_lines'] for r in results):,}",
            f"**Average Compression:** {sum(r[2]['compression'] for r in results) / len(results):.1f}%" if results else "0.0%",
            "",
            "---",
            "",
            "## Module Structure",
            ""
        ]
        
        # Group by parent directory
        modules = defaultdict(list)
        for file_path, _, metrics in results:
            try:
                rel_path = file_path.relative_to(dir_path)
                parent = str(rel_path.parent)
                modules[parent].append((file_path, metrics))
            except ValueError:
                modules['root'].append((file_path, metrics))
        
        for module, files in sorted(modules.items()):
            lines.append(f"### `{module}/`")
            lines.append("")
            lines.append(f"- **Files:** {len(files)}")
            lines.append(f"- **Total Lines:** {sum(f[1]['original_lines'] for f in files):,}")
            lines.append(f"- **Functions:** {sum(f[1]['functions'] for f in files):,}")
            lines.append(f"- **Classes:** {sum(f[1]['classes'] for f in files):,}")
            lines.append("")
        
        # Top patterns summary
        lines.append("---")
        lines.append("")
        lines.append("## Pattern Summary")
        lines.append("")
        lines.append("See `pattern_report.md` for detailed duplication analysis.")
        lines.append("")
        lines.append("**Usage:**")
        lines.append("")
        lines.append("```text")
        lines.append("# Load this overview first, then:")
        lines.append("1. Read module summaries for subsystem details")
        lines.append("2. Read file shorthands for specific files")
        lines.append("3. Check pattern report for refactoring candidates")
        lines.append("```")
        
        return '\n'.join(lines)
    
    def _generate_module_summaries(self, results: List[Tuple[Path, str, Dict]], output_dir: Path) -> Dict[str, Path]:
        """Generate Layer 2: Module Summaries."""
        module_paths = {}
        
        # Group by parent directory
        modules = defaultdict(list)
        for file_path, shorthand, metrics in results:
            parent = file_path.parent.name
            modules[parent].append((file_path, shorthand, metrics))
        
        for module, files in modules.items():
            module_path = output_dir / f"{module}.md"
            lines = [
                f"# Module: {module}",
                "",
                f"**Files:** {len(files)}",
                f"**Total Lines:** {sum(f[2]['original_lines'] for f in files):,}",
                "",
                "---",
                ""
            ]
            
            for file_path, shorthand, metrics in files:
                lines.append(f"## {file_path.name}")
                lines.append("")
                lines.append(f"- Functions: {metrics['functions']}")
                lines.append(f"- Classes: {metrics['classes']}")
                lines.append(f"- Compression: {metrics['compression']:.1f}%")
                lines.append("")
                # Include first 50 lines of shorthand as preview
                preview_lines = shorthand.split('\n')[:50]
                lines.extend(preview_lines)
                if len(shorthand.split('\n')) > 50:
                    lines.append(f"\n*... see file_shorthands/{file_path.name} for full shorthand*")
                lines.append("")
                lines.append("---")
                lines.append("")
            
            module_path.write_text('\n'.join(lines))
            module_paths[module] = module_path
        
        return module_paths
    
    def _generate_file_shorthands(self, results: List[Tuple[Path, str, Dict]], output_dir: Path) -> Dict[str, Path]:
        """Generate Layer 3: File Shorthands."""
        file_paths = {}
        
        for file_path, shorthand, metrics in results:
            output_path = output_dir / f"{file_path.name}.md"
            
            # Add header
            header = [
                f"# Shorthand: {file_path.name}",
                "",
                f"**Original:** {metrics['original_lines']:,} lines",
                f"**Shorthand:** {metrics['shorthand_lines']} lines",
                f"**Compression:** {metrics['compression']:.1f}%",
                "",
                "---",
                ""
            ]
            
            content = '\n'.join(header) + shorthand
            output_path.write_text(content)
            file_paths[str(file_path)] = output_path
        
        return file_paths
    
    def _generate_pattern_report(self, results: List[Tuple[Path, str, Dict]]) -> str:
        """Generate Layer 4: Pattern Report."""
        # Collect all signatures
        all_signatures = []
        for file_path, _, _ in results:
            self.generator.parser.parse_file(file_path)
            all_signatures.extend(self.generator.parser.functions)
        
        # Find patterns
        self.generator.pattern_scanner.index_signatures(all_signatures)
        patterns = self.generator.pattern_scanner.find_patterns()
        
        lines = [
            "# Pattern Report",
            "",
            f"**Total Patterns Found:** {len(patterns)}",
            f"**Functions Analyzed:** {len(all_signatures)}",
            "",
            "---",
            ""
        ]
        
        # Group by frequency
        high_freq = [p for p in patterns if p.frequency >= 5]
        med_freq = [p for p in patterns if 3 <= p.frequency < 5]
        low_freq = [p for p in patterns if p.frequency < 3]
        
        if high_freq:
            lines.append("## High Frequency Patterns (5+ occurrences)")
            lines.append("")
            for pattern in high_freq[:10]:
                lines.append(f"### Pattern `{pattern.pattern_id}`")
                lines.append(f"- **Type:** {pattern.pattern_type}")
                lines.append(f"- **Frequency:** {pattern.frequency}")
                lines.append(f"- **Similarity:** {pattern.similarity:.0f}%")
                lines.append(f"- **Files:** {', '.join(pattern.files[:5])}")
                lines.append("")
        
        if med_freq:
            lines.append("## Medium Frequency Patterns (3-4 occurrences)")
            lines.append("")
            for pattern in med_freq[:10]:
                lines.append(f"### Pattern `{pattern.pattern_id}`")
                lines.append(f"- **Frequency:** {pattern.frequency}")
                lines.append(f"- **Similarity:** {pattern.similarity:.0f}%")
                lines.append("")
        
        if low_freq:
            lines.append(f"## Low Frequency Patterns ({len(low_freq)} patterns)")
            lines.append("")
            lines.append("See detailed analysis in full shorthand files.")
        
        return '\n'.join(lines)
```

---

## 9. Step 7: CLI Interface

### 9.1 Create `ai_shorthand/cli.py`

```python
"""
CLI Interface for AI Shorthand Tool.
"""

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress
from pathlib import Path

from .shorthand_generator import ShorthandGenerator, ShorthandConfig
from .duplication_detector import DuplicationDetector
from .layered_output import LayeredOutput


console = Console()


@click.group()
@click.version_option(version='1.0.0')
def main():
    """AI-Optimized Shorthand Tool
    
    Compress codebases 10-20x while preserving structure and annotating patterns.
    Enables AI reasoning on large codebases that don't fit in context.
    """
    pass


@main.command()
@click.argument('directory', type=click.Path(exists=True))
@click.option('--output', '-o', default='shorthand_output', help='Output directory')
@click.option('--level', '-l', default=2, type=click.IntRange(1, 3), help='Compression level (1-3)')
@click.option('--format', '-f', default='layered', type=click.Choice(['layered', 'single', 'json']), help='Output format')
@click.option('--extensions', '-e', default='.py', multiple=True, help='File extensions to process')
@click.option('--exclude', '-x', multiple=True, help='Directories to exclude')
@click.option('--report', is_flag=True, help='Generate duplication report')
def generate(directory, output, level, format, extensions, exclude, report):
    """Generate shorthand for a codebase."""
    
    dir_path = Path(directory).resolve()
    output_dir = Path(output)
    
    console.print(f"🔍 Scanning: {dir_path}")
    console.print(f"📁 Output: {output_dir}")
    console.print(f"🎚️  Level: {level}")
    console.print()
    
    # Create config
    config = ShorthandConfig(
        level=level,
        add_pattern_annotations=True
    )
    
    # Create generator
    generator = ShorthandGenerator(config)
    
    # Process files
    with Progress() as progress:
        task = progress.add_task("[cyan]Processing files...", total=None)
        
        results = generator.generate_directory(dir_path, list(extensions))
        
        progress.update(task, completed=len(results))
    
    console.print(f"✅ Processed {len(results)} files")
    
    # Generate output
    if format == 'layered':
        console.print("\n📊 Generating layered output...")
        layered = LayeredOutput(generator)
        output_paths = layered.generate_all(dir_path, output_dir)
        
        console.print(f"✅ Overview: {output_paths['overview']}")
        console.print(f"✅ Modules: {output_paths['modules']}")
        console.print(f"✅ Files: {output_paths['files']}")
        console.print(f"✅ Patterns: {output_paths['patterns']}")
    
    # Generate duplication report
    if report:
        console.print("\n🔍 Generating duplication report...")
        
        # Collect all signatures
        all_sigs = []
        for file_path, _, _ in results:
            generator.parser.parse_file(file_path)
            all_sigs.extend(generator.parser.functions)
        
        detector = DuplicationDetector(generator.pattern_scanner)
        duplicates = detector.analyze(all_sigs)
        
        report_path = output_dir / "DUPLICATION_REPORT.md"
        detector.generate_report(report_path, format='markdown')
        
        console.print(f"✅ Report: {report_path}")
        console.print(f"📊 Found {len(duplicates)} duplicate patterns")
    
    # Print summary
    console.print("\n📈 Summary:")
    table = Table()
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    total_orig = sum(r[2]['original_lines'] for r in results)
    total_short = sum(r[2]['shorthand_lines'] for r in results)
    avg_comp = sum(r[2]['compression'] for r in results) / len(results) if results else 0
    
    table.add_row("Files Processed", str(len(results)))
    table.add_row("Original Lines", f"{total_orig:,}")
    table.add_row("Shorthand Lines", f"{total_short:,}")
    table.add_row("Avg Compression", f"{avg_comp:.1f}%")
    
    console.print(table)


@main.command()
@click.argument('file', type=click.Path(exists=True))
@click.option('--level', '-l', default=2, type=click.IntRange(1, 3))
def preview(file, level):
    """Preview shorthand for a single file."""
    
    file_path = Path(file).resolve()
    config = ShorthandConfig(level=level)
    generator = ShorthandGenerator(config)
    
    shorthand, metrics = generator.generate_file(file_path)
    
    console.print(f"# Shorthand Preview: {file_path.name}")
    console.print(f"# Original: {metrics['original_lines']} lines")
    console.print(f"# Shorthand: {metrics['shorthand_lines']} lines")
    console.print(f"# Compression: {metrics['compression']:.1f}%")
    console.print()
    console.print(shorthand)


@main.command()
@click.argument('directory', type=click.Path(exists=True))
def stats(directory):
    """Show statistics for a codebase."""
    
    dir_path = Path(directory).resolve()
    config = ShorthandConfig(level=2)
    generator = ShorthandGenerator(config)
    
    results = generator.generate_directory(dir_path)
    
    # Calculate stats
    total_files = len(results)
    total_orig = sum(r[2]['original_lines'] for r in results)
    total_short = sum(r[2]['shorthand_lines'] for r in results)
    total_funcs = sum(r[2]['functions'] for r in results)
    total_classes = sum(r[2]['classes'] for r in results)
    avg_comp = sum(r[2]['compression'] for r in results) / len(results) if results else 0
    
    console.print(f"📊 Statistics for: {dir_path}")
    console.print()
    
    table = Table()
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Total Files", str(total_files))
    table.add_row("Total Lines (Original)", f"{total_orig:,}")
    table.add_row("Total Lines (Shorthand)", f"{total_short:,}")
    table.add_row("Total Functions", f"{total_funcs:,}")
    table.add_row("Total Classes", f"{total_classes:,}")
    table.add_row("Avg Compression", f"{avg_comp:.1f}%")
    table.add_row("Est. Token Reduction", f"{(1 - total_short/total_orig)*100:.1f}%" if total_orig else "0%")
    
    console.print(table)


if __name__ == '__main__':
    main()
```

---

## 10. Step 8: Testing Strategy

### 10.1 Create `tests/test_shorthand.py`

```python
"""
Tests for AI Shorthand Tool.
"""

import pytest
from pathlib import Path
import tempfile
import ast

from ai_shorthand.ast_parser import ASTParser, FunctionSignature
from ai_shorthand.pattern_scanner import PatternScanner
from ai_shorthand.shorthand_generator import ShorthandGenerator, ShorthandConfig
from ai_shorthand.duplication_detector import DuplicationDetector


class TestASTParser:
    """Test AST parser functionality."""
    
    def test_parse_simple_function(self):
        """Test parsing a simple function."""
        code = """
def hello(name: str) -> str:
    \"\"\"Say hello.\"\"\"
    return f"Hello, {name}!"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            parser = ASTParser()
            result = parser.parse_file(Path(f.name))
            
            assert result is True
            assert len(parser.functions) == 1
            assert parser.functions[0].name == 'hello'
            assert parser.functions[0].docstring == 'Say hello.'
    
    def test_parse_class(self):
        """Test parsing a class."""
        code = """
class MyClass:
    \"\"\"A test class.\"\"\"
    
    def method(self):
        pass
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            parser = ASTParser()
            result = parser.parse_file(Path(f.name))
            
            assert result is True
            assert len(parser.classes) == 1
            assert parser.classes[0].name == 'MyClass'


class TestPatternScanner:
    """Test pattern scanning functionality."""
    
    def test_normalize_signature(self):
        """Test signature normalization."""
        scanner = PatternScanner()
        
        sig1 = FunctionSignature(
            name='validate_path',
            file='test.py',
            line=1,
            end_line=10,
            args='path: str',
            returns='bool',
            docstring='Validate path'
        )
        
        sig2 = FunctionSignature(
            name='check_path',
            file='test2.py',
            line=1,
            end_line=10,
            args='path: str',
            returns='bool',
            docstring='Check path'
        )
        
        norm1 = scanner._normalize_signature(sig1)
        norm2 = scanner._normalize_signature(sig2)
        
        # Should normalize to same base
        assert 'check' in norm1
        assert 'check' in norm2
    
    def test_compute_similarity(self):
        """Test similarity computation."""
        scanner = PatternScanner()
        
        sig1 = FunctionSignature(
            name='validate_path',
            file='test.py',
            line=1,
            end_line=10,
            args='path: str, allow_symlinks: bool = False',
            returns='bool',
            docstring='Validate file path'
        )
        
        sig2 = FunctionSignature(
            name='validate_path',
            file='test2.py',
            line=1,
            end_line=10,
            args='path: str, allow_symlinks: bool = False',
            returns='bool',
            docstring='Validate file path'
        )
        
        sim = scanner._compute_similarity(sig1, sig2)
        
        # Identical functions should have high similarity
        assert sim > 90


class TestShorthandGenerator:
    """Test shorthand generation."""
    
    def test_generate_shorthand(self):
        """Test shorthand generation."""
        code = """
def hello(name: str) -> str:
    \"\"\"Say hello.\"\"\"
    return f"Hello, {name}!"

class MyClass:
    \"\"\"A test class.\"\"\"
    
    def method(self):
        pass
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            config = ShorthandConfig(level=2)
            generator = ShorthandGenerator(config)
            
            shorthand, metrics = generator.generate_file(Path(f.name))
            
            assert 'def hello(name: str) -> str:' in shorthand
            assert 'class MyClass:' in shorthand
            assert metrics['compression'] > 0


class TestDuplicationDetector:
    """Test duplication detection."""
    
    def test_find_duplicates(self):
        """Test finding duplicates."""
        scanner = PatternScanner(similarity_threshold=0.8)
        
        sig1 = FunctionSignature(
            name='validate_path',
            file='test1.py',
            line=1,
            end_line=10,
            args='path: str',
            returns='bool',
            docstring='Validate path'
        )
        
        sig2 = FunctionSignature(
            name='validate_path',
            file='test2.py',
            line=1,
            end_line=10,
            args='path: str',
            returns='bool',
            docstring='Validate path'
        )
        
        scanner.index_signatures([sig1, sig2])
        patterns = scanner.find_patterns()
        
        assert len(patterns) > 0
        assert patterns[0].frequency == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

---

## 11. Step 9: Integration

### 11.1 Integration with Workspace Scanner

Create `workspace-scanner/scanner/shorthand_integration.py`:

```python
"""
Integration: Add shorthand generation to workspace scanner.
"""

import click
from pathlib import Path

from ai_shorthand.cli import generate as shorthand_generate


@click.command()
@click.argument('workspace', default='.')
@click.option('--output', '-o', default='shorthand_output')
@click.option('--level', '-l', default=2)
def generate_shorthand(workspace, output, level):
    """Generate AI-optimized shorthand for workspace."""
    
    # Call shorthand generator
    shorthand_generate(
        directory=workspace,
        output=output,
        level=level,
        format='layered',
        extensions=['.py'],
        exclude=['.git', '__pycache__', '.venv', 'venv'],
        report=True
    )
```

Add to workspace scanner CLI:

```python
# In workspace-scanner/scanner/cli.py

@main.command()
@click.argument('workspace', default='.')
@click.option('--output', '-o', default='shorthand_output')
def shorthand(workspace, output):
    """Generate AI-optimized shorthand for workspace."""
    from .shorthand_integration import generate_shorthand
    generate_shorthand(workspace, output)
```

---

## 12. Step 10: Documentation

### 12.1 Create README.md

```markdown
# AI-Optimized Shorthand Tool

Compress codebases 10-20x while preserving structure and annotating patterns.

## Installation

```bash
pip install -e .
```

## Quick Start

```bash
# Generate shorthand for directory
ai-shorthand generate /path/to/codebase --output shorthand_output/

# Preview single file
ai-shorthand preview myfile.py

# Show statistics
ai-shorthand stats /path/to/codebase
```

## Output Layers

1. **repo_overview.md** - High-level architecture (500 tokens)
2. **module_summaries/** - Per-module details (2k tokens)
3. **file_shorthands/** - Compressed file representations (10k tokens)
4. **pattern_report.md** - Duplication analysis (500 tokens)

**Total:** ~13k tokens for 20k LOC codebase

## Compression Levels

- **Level 1:** Signatures only (~20x compression)
- **Level 2:** Structure + docstrings (~10x compression)
- **Level 3:** Semantic + patterns (~5x compression)

## Example Output

```python
# Shorthand: super_editor_complete.py
# Original: 1,721 lines
# Shorthand: 89 lines
# Compression: 94.8%

def validate_path(path, allow_symlinks=False) -> bool:
  """Validate file path to prevent path traversal attacks."""
  [PATTERN: Path validation chain - appears 12x across 8 files]
  [SIMILAR: validate_path (kb_manager.py, 95%), check_path (deadlink.py, 87%)]
  [IMPLEMENTATION: ~45 lines]
```

## License

MIT
```

---

## 13. Implementation Checklist

### Phase 1: Core Implementation (2 hours)

- [ ] Create project structure
- [ ] Implement `ast_parser.py`
- [ ] Implement `pattern_scanner.py`
- [ ] Implement `shorthand_generator.py`
- [ ] Write basic tests

### Phase 2: Advanced Features (2 hours)

- [ ] Implement `duplication_detector.py`
- [ ] Implement `layered_output.py`
- [ ] Implement CLI interface
- [ ] Add progress bars and rich output
- [ ] Write integration tests

### Phase 3: Testing & Polish (1 hour)

- [ ] Test on sample codebase
- [ ] Verify compression ratios
- [ ] Test pattern detection accuracy
- [ ] Fix bugs
- [ ] Update documentation

### Phase 4: Integration (1 hour)

- [ ] Integrate with workspace scanner
- [ ] Test on full workspace
- [ ] Generate sample output
- [ ] Create usage examples

---

**Total Estimated Time:** 6 hours  
**Lines of Code:** ~1,200  
**Test Coverage Target:** 80%+

---

*Ready to implement! Start with Phase 1 and work through systematically.*
