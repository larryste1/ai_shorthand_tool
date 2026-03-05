"""
Layered Output - Generates multi-layer codebase summaries.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from collections import defaultdict

from .ast_parser import FunctionSignature, ClassSignature
from .pattern_scanner import Pattern
from .file_discovery import FileInfo


@dataclass
class LayerConfig:
    """Configuration for layered output generation."""
    overview_tokens: int = 500
    module_tokens: int = 2000
    file_tokens: int = 10000
    include_architecture: bool = True
    include_dependencies: bool = True
    include_patterns: bool = True
    include_metrics: bool = True


class LayeredOutput:
    """Generate layered codebase documentation."""

    def __init__(self, config: LayerConfig = None):
        self.config = config or LayerConfig()
        self.layers: Dict[str, str] = {}

    def generate_all(
        self,
        files: List[FileInfo],
        shorthands: Dict[str, str],
        metrics: Dict[str, Dict],
        patterns: List[Pattern],
        output_dir: Path
    ) -> Dict[str, Path]:
        """
        Generate all layers of output.

        Args:
            files: Discovered files
            shorthands: File shorthands
            metrics: File metrics
            patterns: Detected patterns
            output_dir: Output directory

        Returns:
            Dict mapping layer names to output paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        paths = {}

        # Layer 1: Repository Overview
        overview_path = output_dir / "repo_overview.md"
        overview_path.write_text(self.generate_overview(files, metrics, patterns))
        paths["overview"] = overview_path

        # Layer 2: Module Summaries
        module_summaries = self.generate_module_summaries(files, shorthands, metrics)
        module_dir = output_dir / "module_summaries"
        module_dir.mkdir(exist_ok=True)

        for module_name, content in module_summaries.items():
            module_path = module_dir / f"{module_name}.md"
            module_path.write_text(content)
        paths["modules"] = module_dir

        # Layer 3: File Shorthands
        shorthand_dir = output_dir / "file_shorthands"
        shorthand_dir.mkdir(exist_ok=True)

        for file_path, shorthand in shorthands.items():
            # Create safe filename
            safe_name = Path(file_path).name.replace('.py', '_shorthand.md')
            shorthand_path = shorthand_dir / safe_name
            shorthand_path.write_text(shorthand)
        paths["shorthands"] = shorthand_dir

        # Layer 4: Pattern Report
        pattern_path = output_dir / "pattern_report.md"
        pattern_path.write_text(self.generate_pattern_report(patterns, metrics))
        paths["patterns"] = pattern_path

        # Layer 5: Architecture Map (optional)
        if self.config.include_architecture:
            arch_path = output_dir / "architecture_map.md"
            arch_path.write_text(self.generate_architecture_map(files, shorthands))
            paths["architecture"] = arch_path

        self.layers = paths
        return paths

    def generate_overview(
        self,
        files: List[FileInfo],
        metrics: Dict[str, Dict],
        patterns: List[Pattern]
    ) -> str:
        """Generate repository overview (Layer 1)."""
        total_lines = sum(f.lines for f in files)
        total_size = sum(f.size for f in files)

        # Count by extension
        by_extension: Dict[str, int] = defaultdict(int)
        for f in files:
            by_extension[f.extension] += 1

        # Pattern stats
        total_patterns = len(patterns)
        high_freq_patterns = [p for p in patterns if p.frequency >= 3]

        lines = [
            "# Repository Overview",
            "",
            "## Summary",
            "",
            f"- **Total Files:** {len(files)}",
            f"- **Total Lines:** {total_lines:,}",
            f"- **Total Size:** {total_size / 1024:.1f} KB",
            f"- **Average File Size:** {total_size / len(files) / 1024:.1f} KB" if files else "- **Average File Size:** N/A",
            "",
            "## File Types",
            "",
        ]

        for ext, count in sorted(by_extension.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- **{ext}:** {count} files")

        lines.extend([
            "",
            "## Pattern Analysis",
            "",
            f"- **Total Patterns Detected:** {total_patterns}",
            f"- **High-Frequency Patterns (3+):** {len(high_freq_patterns)}",
            "",
        ])

        # Top patterns
        if patterns:
            lines.append("### Top Patterns")
            lines.append("")
            for pattern in sorted(patterns, key=lambda p: p.frequency, reverse=True)[:5]:
                lines.append(
                    f"- **{pattern.description}** "
                    f"(freq: {pattern.frequency}, sim: {pattern.similarity:.0f}%)"
                )
            lines.append("")

        # Module structure
        modules = self._extract_modules(files)
        lines.extend([
            "## Module Structure",
            "",
        ])

        for module, module_files in sorted(modules.items()):
            lines.append(f"- **{module}/:** {len(module_files)} files")

        lines.extend([
            "",
            "---",
            "*Generated by AI Shorthand Tool*",
        ])

        return '\n'.join(lines)

    def generate_module_summaries(
        self,
        files: List[FileInfo],
        shorthands: Dict[str, str],
        metrics: Dict[str, Dict]
    ) -> Dict[str, str]:
        """Generate module-level summaries (Layer 2)."""
        modules = self._extract_modules(files)
        summaries = {}

        for module_name, module_files in modules.items():
            lines = [
                f"# Module: {module_name}",
                "",
                "## Files",
                "",
            ]

            module_metrics = {
                str(f.path): metrics.get(str(f.path), {})
                for f in module_files
            }

            total_lines = sum(f.lines for f in module_files)
            total_functions = sum(
                m.get("functions", 0) for m in module_metrics.values()
            )
            total_classes = sum(
                m.get("classes", 0) for m in module_metrics.values()
            )

            lines.append(f"- **Files:** {len(module_files)}")
            lines.append(f"- **Total Lines:** {total_lines}")
            lines.append(f"- **Functions:** {total_functions}")
            lines.append(f"- **Classes:** {total_classes}")
            lines.append("")

            # File details
            lines.append("## File Details")
            lines.append("")

            for f in sorted(module_files, key=lambda x: x.lines, reverse=True):
                file_metrics = module_metrics.get(str(f.path), {})
                compression = file_metrics.get("compression", 0)

                lines.append(f"### {f.relative_path}")
                lines.append("")
                lines.append(f"- Lines: {f.lines}")
                lines.append(f"- Functions: {file_metrics.get('functions', 'N/A')}")
                lines.append(f"- Classes: {file_metrics.get('classes', 'N/A')}")
                lines.append(f"- Compression: {compression:.1f}%")
                lines.append("")

                # Add shorthand preview
                shorthand = shorthands.get(str(f.path), "")
                if shorthand:
                    preview_lines = shorthand.split('\n')[:30]
                    lines.append("```python")
                    lines.extend(preview_lines)
                    lines.append("```")
                    lines.append("")

            summaries[module_name] = '\n'.join(lines)

        return summaries

    def generate_pattern_report(
        self,
        patterns: List[Pattern],
        metrics: Dict[str, Dict]
    ) -> str:
        """Generate pattern report (Layer 4)."""
        lines = [
            "# Pattern Report",
            "",
            "## Summary",
            "",
            f"- **Total Patterns:** {len(patterns)}",
            "",
        ]

        # Group by type
        by_type: Dict[str, List[Pattern]] = defaultdict(list)
        for p in patterns:
            by_type[p.pattern_type].append(p)

        for pattern_type, type_patterns in sorted(by_type.items()):
            lines.append(f"## {pattern_type.title()} Patterns")
            lines.append("")

            for pattern in sorted(type_patterns, key=lambda p: p.frequency, reverse=True):
                lines.append(f"### {pattern.description}")
                lines.append("")
                lines.append(f"- **Pattern ID:** {pattern.pattern_id}")
                lines.append(f"- **Frequency:** {pattern.frequency}")
                lines.append(f"- **Similarity:** {pattern.similarity:.0f}%")
                lines.append(f"- **Files Affected:** {len(pattern.files)}")
                lines.append("")

                lines.append("**Occurrences:**")
                lines.append("")
                for occ in pattern.occurrences[:10]:
                    lines.append(f"- `{occ}`")
                if len(pattern.occurrences) > 10:
                    lines.append(f"- ... and {len(pattern.occurrences) - 10} more")
                lines.append("")

        return '\n'.join(lines)

    def generate_architecture_map(
        self,
        files: List[FileInfo],
        shorthands: Dict[str, str]
    ) -> str:
        """Generate architecture map (Layer 5)."""
        lines = [
            "# Architecture Map",
            "",
            "## Directory Structure",
            "",
            "```",
        ]

        # Build tree structure
        tree = self._build_tree(files)
        lines.extend(self._format_tree(tree, "", 0, 50))

        lines.extend([
            "```",
            "",
            "## Component Relationships",
            "",
            "### Import Dependencies",
            "",
        ])

        # Analyze imports from shorthands
        import_graph = self._analyze_imports(shorthands)

        for source, targets in sorted(import_graph.items())[:10]:
            if targets:
                lines.append(f"- **{source}** → {', '.join(targets[:5])}")
                if len(targets) > 5:
                    lines.append(f"  - ... and {len(targets) - 5} more")

        lines.extend([
            "",
            "---",
            "*Generated by AI Shorthand Tool*",
        ])

        return '\n'.join(lines)

    def _extract_modules(self, files: List[FileInfo]) -> Dict[str, List[FileInfo]]:
        """Extract modules from file paths."""
        modules: Dict[str, List[FileInfo]] = defaultdict(list)

        for f in files:
            # Use parent directory as module
            parent = Path(f.relative_path).parent
            module_name = str(parent) if str(parent) != '.' else 'root'
            modules[module_name].append(f)

        return dict(modules)

    def _build_tree(
        self,
        files: List[FileInfo],
        max_depth: int = 5
    ) -> Dict[str, Any]:
        """Build directory tree structure."""
        tree: Dict[str, Any] = {}

        for f in files:
            parts = Path(f.relative_path).parts
            current = tree

            for i, part in enumerate(parts[:-1]):
                if part not in current:
                    current[part] = {}
                current = current[part]

                if i >= max_depth:
                    break

            if len(parts) <= max_depth + 1:
                current[parts[-1]] = f"{f.lines} lines"

        return tree

    def _format_tree(
        self,
        tree: Dict[str, Any],
        prefix: str,
        depth: int,
        max_items: int
    ) -> List[str]:
        """Format tree as ASCII art."""
        lines = []
        items = list(tree.items())[:max_items]

        for i, (name, content) in enumerate(items):
            is_last = i == len(items) - 1
            connector = "└── " if is_last else "├── "

            if isinstance(content, dict):
                lines.append(f"{prefix}{connector}{name}/")
                new_prefix = prefix + ("    " if is_last else "│   ")
                lines.extend(self._format_tree(content, new_prefix, depth + 1, max_items))
            else:
                lines.append(f"{prefix}{connector}{name} ({content})")

        if len(tree) > max_items:
            lines.append(f"{prefix}└── ... ({len(tree) - max_items} more)")

        return lines

    def _analyze_imports(
        self,
        shorthands: Dict[str, str]
    ) -> Dict[str, List[str]]:
        """Analyze import dependencies from shorthands."""
        import_graph: Dict[str, List[str]] = defaultdict(list)

        for file_path, shorthand in shorthands.items():
            source_name = Path(file_path).stem

            for line in shorthand.split('\n'):
                if line.startswith('import '):
                    target = line.split()[1].split('.')[0]
                    if target != source_name:
                        import_graph[source_name].append(target)

        # Deduplicate
        for source in import_graph:
            import_graph[source] = list(set(import_graph[source]))

        return dict(import_graph)

    def get_token_estimate(self) -> Dict[str, int]:
        """Estimate token count for each layer."""
        estimates = {}

        for layer_name, path in self.layers.items():
            if isinstance(path, Path):
                content = path.read_text()
                # Rough estimate: 1 token ≈ 4 characters
                estimates[layer_name] = len(content) // 4
            elif isinstance(path, Path):
                # Directory - sum all files
                total = sum(
                    f.read_text().__len__() // 4
                    for f in path.glob('*')
                    if f.is_file()
                )
                estimates[layer_name] = total

        return estimates
