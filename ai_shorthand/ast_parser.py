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
    is_method: bool = False
    class_name: Optional[str] = None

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
            "body_lines": self.body_lines,
            "is_method": self.is_method,
            "class_name": self.class_name
        }

    @property
    def full_name(self) -> str:
        """Get full qualified name (e.g., ClassName.method_name)."""
        if self.class_name:
            return f"{self.class_name}.{self.name}"
        return self.name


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
        self.constants: List[str] = []
        self.file_path: str = ""

    def parse_file(self, file_path: Path) -> bool:
        """Parse a single Python file."""
        try:
            source = file_path.read_text(encoding='utf-8', errors='ignore')
            tree = ast.parse(source, filename=str(file_path))

            # Reset state
            self.functions = []
            self.classes = []
            self.imports = []
            self.constants = []
            self.file_path = str(file_path)

            # Extract imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ''
                    for alias in node.names:
                        self.imports.append(f"{module}.{alias.name}")

            # Extract module-level constants
            for node in ast.iter_child_nodes(tree):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            if target.id.isupper():
                                self.constants.append(target.id)

            # Extract classes and functions
            for node in ast.iter_child_nodes(tree):
                if isinstance(node, ast.ClassDef):
                    class_sig = self._extract_class(node)
                    self.classes.append(class_sig)
                    # Add methods to functions list too
                    self.functions.extend(class_sig.methods)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    func_sig = self._extract_function(node)
                    self.functions.append(func_sig)

            return True

        except SyntaxError as e:
            print(f"Syntax error in {file_path}: {e}")
            return False
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return False

    def _extract_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        class_name: Optional[str] = None
    ) -> FunctionSignature:
        """Extract function signature from AST node."""
        try:
            args = ast.unparse(node.args)
        except Exception:
            args = str(node.args)

        try:
            returns = ast.unparse(node.returns) if node.returns else None
        except Exception:
            returns = None

        docstring = ast.get_docstring(node)
        decorators = []
        for d in node.decorator_list:
            try:
                decorators.append(ast.unparse(d))
            except Exception:
                decorators.append(str(d))

        # Calculate body lines
        body_lines = 0
        if hasattr(node, 'end_lineno') and node.end_lineno:
            body_lines = node.end_lineno - node.lineno - 1

        return FunctionSignature(
            name=node.name,
            file=self.file_path,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno + body_lines),
            args=args,
            returns=returns,
            docstring=docstring,
            decorators=decorators,
            body_lines=body_lines,
            is_method=class_name is not None,
            class_name=class_name
        )

    def _extract_class(self, node: ast.ClassDef) -> ClassSignature:
        """Extract class signature from AST node."""
        bases = []
        for b in node.bases:
            try:
                bases.append(ast.unparse(b))
            except Exception:
                bases.append(str(b))

        docstring = ast.get_docstring(node)

        # Extract methods
        methods = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(self._extract_function(item, class_name=node.name))

        return ClassSignature(
            name=node.name,
            file=self.file_path,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno),
            bases=bases,
            docstring=docstring,
            methods=methods
        )

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of parsed file."""
        return {
            "file": self.file_path,
            "functions": len(self.functions),
            "classes": len(self.classes),
            "imports": len(self.imports),
            "constants": len(self.constants),
            "function_sigs": [f.to_dict() for f in self.functions],
            "class_sigs": [c.to_dict() for c in self.classes],
            "imports_list": self.imports,
            "constants_list": self.constants
        }

    def get_all_signatures(self) -> List[FunctionSignature]:
        """Get all function signatures (including methods)."""
        return self.functions.copy()
