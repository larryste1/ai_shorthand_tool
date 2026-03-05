"""
Duplication Detector - Analyzes and reports code duplication.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path
import json

from .ast_parser import FunctionSignature
from .pattern_scanner import Pattern, PatternScanner


@dataclass
class DuplicationReport:
    """Represents a duplication analysis report."""
    total_functions: int
    duplicate_patterns: int
    total_duplicates: int  # Number of duplicated functions
    duplication_rate: float  # Percentage of duplicated code
    estimated_waste: int  # Estimated lines of duplicate code
    patterns: List[Pattern] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_functions": self.total_functions,
            "duplicate_patterns": self.duplicate_patterns,
            "total_duplicates": self.total_duplicates,
            "duplication_rate": self.duplication_rate,
            "estimated_waste": self.estimated_waste,
            "patterns": [p.to_dict() for p in self.patterns],
            "recommendations": self.recommendations
        }


@dataclass
class DuplicateGroup:
    """A group of duplicate functions."""
    group_id: str
    functions: List[FunctionSignature]
    similarity: float
    suggested_refactor: str


class DuplicationDetector:
    """Detect and analyze code duplication."""

    def __init__(self, pattern_scanner: PatternScanner = None):
        self.pattern_scanner = pattern_scanner or PatternScanner()
        self.reports: Dict[str, DuplicationReport] = {}

    def analyze_patterns(
        self,
        signatures: List[FunctionSignature],
        min_frequency: int = 2
    ) -> DuplicationReport:
        """
        Analyze signatures for duplication patterns.

        Args:
            signatures: List of function signatures
            min_frequency: Minimum occurrences to consider as duplicate

        Returns:
            DuplicationReport with analysis results
        """
        # Index signatures
        self.pattern_scanner.index_signatures(signatures)

        # Find patterns
        patterns = self.pattern_scanner.find_patterns()

        # Filter by frequency
        significant_patterns = [
            p for p in patterns
            if p.frequency >= min_frequency
        ]

        # Calculate metrics
        total_functions = len(signatures)
        duplicate_functions = set()
        estimated_waste = 0

        for pattern in significant_patterns:
            # Count unique duplicate occurrences
            for sig in pattern.signatures:
                duplicate_functions.add(f"{sig.file}:{sig.full_name}")
                # Estimate wasted lines (all but one occurrence is waste)
                if pattern.frequency > 1:
                    estimated_waste += sig.body_lines

        total_duplicates = len(duplicate_functions)
        duplication_rate = (
            (total_duplicates / total_functions * 100)
            if total_functions > 0 else 0
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            significant_patterns,
            duplication_rate
        )

        report = DuplicationReport(
            total_functions=total_functions,
            duplicate_patterns=len(significant_patterns),
            total_duplicates=total_duplicates,
            duplication_rate=duplication_rate,
            estimated_waste=estimated_waste,
            patterns=significant_patterns,
            recommendations=recommendations
        )

        return report

    def _generate_recommendations(
        self,
        patterns: List[Pattern],
        duplication_rate: float
    ) -> List[str]:
        """Generate refactoring recommendations."""
        recommendations = []

        # Overall duplication assessment
        if duplication_rate > 30:
            recommendations.append(
                "⚠️ HIGH DUPLICATION: Consider a major refactoring initiative. "
                f"{duplication_rate:.1f}% of code appears duplicated."
            )
        elif duplication_rate > 15:
            recommendations.append(
                "⚡ MODERATE DUPLICATION: Target high-frequency patterns for refactoring."
            )
        elif duplication_rate > 5:
            recommendations.append(
                "✅ LOW DUPLICATION: Codebase has good deduplication. "
                "Focus on isolated patterns."
            )
        else:
            recommendations.append(
                "✅ EXCELLENT: Minimal code duplication detected."
            )

        # Pattern-specific recommendations
        top_patterns = sorted(patterns, key=lambda p: p.frequency, reverse=True)[:5]

        for i, pattern in enumerate(top_patterns, 1):
            if pattern.frequency >= 5:
                recommendations.append(
                    f"📌 PATTERN #{i}: Extract '{pattern.description}' "
                    f"({pattern.frequency} occurrences, {pattern.similarity:.0f}% similar) "
                    "into a shared utility function."
                )
            elif pattern.pattern_type == 'decorator':
                recommendations.append(
                    f"📌 PATTERN #{i}: {pattern.description} - "
                    "Ensure consistent usage across codebase."
                )

        # File-specific recommendations
        file_duplication: Dict[str, int] = {}
        for pattern in patterns:
            for file_path in pattern.files:
                file_duplication[file_path] = (
                    file_duplication.get(file_path, 0) + pattern.frequency
                )

        hotspots = sorted(
            file_duplication.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]

        for file_path, count in hotspots:
            if count >= 10:
                recommendations.append(
                    f"🔥 HOTSPOT: {file_path} has {count} pattern occurrences. "
                    "Consider splitting into modules."
                )

        return recommendations

    def find_similar_functions(
        self,
        query_signature: FunctionSignature,
        signatures: List[FunctionSignature],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find functions similar to a query.

        Args:
            query_signature: Function to find similarities for
            signatures: Pool of functions to search
            limit: Maximum results to return

        Returns:
            List of similar functions with similarity scores
        """
        similarities = []

        for sig in signatures:
            if sig == query_signature:
                continue

            sim = self.pattern_scanner._compute_similarity(query_signature, sig)
            if sim >= 50:  # Minimum threshold
                similarities.append({
                    "signature": sig,
                    "similarity": sim,
                    "location": f"{sig.file}:{sig.full_name}"
                })

        # Sort by similarity
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:limit]

    def export_report(
        self,
        report: DuplicationReport,
        output_path: Path,
        format: str = "markdown"
    ) -> str:
        """
        Export duplication report to file.

        Args:
            report: Report to export
            output_path: Output file path
            format: Output format (markdown, json, text)

        Returns:
            Path to exported file
        """
        if format == "json":
            content = json.dumps(report.to_dict(), indent=2)
        elif format == "markdown":
            content = self._format_markdown(report)
        else:
            content = self._format_text(report)

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content)

        return str(output_path)

    def _format_markdown(self, report: DuplicationReport) -> str:
        """Format report as Markdown."""
        lines = [
            "# Code Duplication Report",
            "",
            "## Summary",
            "",
            f"- **Total Functions Analyzed:** {report.total_functions}",
            f"- **Duplicate Patterns Found:** {report.duplicate_patterns}",
            f"- **Total Duplicated Functions:** {report.total_duplicates}",
            f"- **Duplication Rate:** {report.duplication_rate:.1f}%",
            f"- **Estimated Wasted Lines:** {report.estimated_waste}",
            "",
            "## Recommendations",
            "",
        ]

        for rec in report.recommendations:
            lines.append(f"- {rec}")

        lines.extend([
            "",
            "## Detected Patterns",
            "",
        ])

        # Group patterns by type
        by_type: Dict[str, List[Pattern]] = {}
        for pattern in report.patterns:
            by_type.setdefault(pattern.pattern_type, []).append(pattern)

        for pattern_type, patterns in by_type.items():
            lines.append(f"### {pattern_type.title()} Patterns")
            lines.append("")

            for pattern in sorted(patterns, key=lambda p: p.frequency, reverse=True)[:10]:
                lines.append(f"#### Pattern: {pattern.description}")
                lines.append("")
                lines.append(f"- **Frequency:** {pattern.frequency}")
                lines.append(f"- **Similarity:** {pattern.similarity:.0f}%")
                lines.append(f"- **Files:** {len(pattern.files)}")
                lines.append("")
                lines.append("**Occurrences:**")
                for occ in pattern.occurrences[:5]:
                    lines.append(f"- `{occ}`")
                if len(pattern.occurrences) > 5:
                    lines.append(f"- ... and {len(pattern.occurrences) - 5} more")
                lines.append("")

        return '\n'.join(lines)

    def _format_text(self, report: DuplicationReport) -> str:
        """Format report as plain text."""
        lines = [
            "CODE DUPLICATION REPORT",
            "=" * 50,
            "",
            f"Total Functions: {report.total_functions}",
            f"Duplicate Patterns: {report.duplicate_patterns}",
            f"Total Duplicates: {report.total_duplicates}",
            f"Duplication Rate: {report.duplication_rate:.1f}%",
            f"Estimated Waste: {report.estimated_waste} lines",
            "",
            "RECOMMENDATIONS:",
            "-" * 30,
        ]

        for rec in report.recommendations:
            lines.append(f"  {rec}")

        lines.extend([
            "",
            "TOP PATTERNS:",
            "-" * 30,
        ])

        for pattern in sorted(report.patterns, key=lambda p: p.frequency, reverse=True)[:5]:
            lines.append(
                f"  [{pattern.pattern_type}] {pattern.description} "
                f"(freq: {pattern.frequency}, sim: {pattern.similarity:.0f}%)"
            )

        return '\n'.join(lines)

    def get_duplication_hotspots(
        self,
        report: DuplicationReport,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get files with highest duplication."""
        file_stats: Dict[str, Dict[str, int]] = {}

        for pattern in report.patterns:
            for file_path in pattern.files:
                if file_path not in file_stats:
                    file_stats[file_path] = {
                        "patterns": 0,
                        "occurrences": 0
                    }
                file_stats[file_path]["patterns"] += 1
                file_stats[file_path]["occurrences"] += pattern.frequency

        # Sort by occurrences
        hotspots = [
            {"file": f, **stats}
            for f, stats in file_stats.items()
        ]
        hotspots.sort(key=lambda x: x["occurrences"], reverse=True)

        return hotspots[:limit]
