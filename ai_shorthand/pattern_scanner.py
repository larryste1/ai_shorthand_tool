"""
Pattern Scanner for detecting duplicate and similar code patterns.
"""

import hashlib
from collections import defaultdict
from typing import List, Dict, Tuple, Any, Set
from dataclasses import dataclass, field
import difflib
from functools import lru_cache

from .ast_parser import FunctionSignature, ClassSignature


@dataclass
class Pattern:
    """Represents a detected pattern."""
    pattern_id: str
    pattern_type: str  # 'function', 'class', 'logic_chain', 'decorator'
    occurrences: List[str]  # List of "file:function_name"
    similarity: float  # 0-100%
    frequency: int
    files: List[str]
    signatures: List[FunctionSignature] = field(default_factory=list)
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "pattern_type": self.pattern_type,
            "occurrences": self.occurrences,
            "similarity": self.similarity,
            "frequency": self.frequency,
            "files": self.files,
            "description": self.description
        }


@dataclass
class PatternCluster:
    """A cluster of similar functions."""
    cluster_id: str
    functions: List[FunctionSignature]
    avg_similarity: float
    representative: FunctionSignature


class PatternScanner:
    """Scan for duplicate and similar patterns."""

    # Common name variations to normalize
    NAME_NORMALIZATIONS = {
        'validate': 'check',
        'verify': 'check',
        'sanitize': 'clean',
        'purify': 'clean',
        'initialize': 'init',
        'setup': 'init',
        'create': 'make',
        'build': 'make',
        'construct': 'make',
        'delete': 'remove',
        'destroy': 'remove',
        'fetch': 'get',
        'retrieve': 'get',
        'obtain': 'get',
        'store': 'save',
        'persist': 'save',
        'write': 'save',
        'read': 'get',
        'load': 'get',
    }

    def __init__(self, similarity_threshold: float = 0.7):
        self.similarity_threshold = similarity_threshold
        self.patterns: Dict[str, Pattern] = {}
        self.clusters: List[PatternCluster] = []
        self.signature_index: Dict[str, List[FunctionSignature]] = defaultdict(list)
        self.decorator_index: Dict[str, List[FunctionSignature]] = defaultdict(list)

    def index_signatures(self, signatures: List[FunctionSignature]):
        """Index signatures by normalized name and decorators."""
        for sig in signatures:
            # Index by normalized name
            normalized = self._normalize_signature(sig)
            self.signature_index[normalized].append(sig)

            # Index by decorators
            for dec in sig.decorators:
                self.decorator_index[dec].append(sig)

    def _normalize_signature(self, sig: FunctionSignature) -> str:
        """Normalize signature for comparison."""
        name = sig.name.lower()

        # Apply normalizations
        for old, new in self.NAME_NORMALIZATIONS.items():
            if name.startswith(old):
                name = name.replace(old, new, 1)
                break

        # Extract args structure (types only)
        args_structure = self._extract_args_structure(sig.args)

        return f"{name}::{args_structure}"

    def _extract_args_structure(self, args: str) -> str:
        """Extract type structure from args, ignoring names."""
        # Simple extraction: get types, replace names with placeholders
        result = args.replace(' ', '')

        # Replace common type patterns
        for type_name in ['str', 'int', 'float', 'bool', 'list', 'dict', 'tuple', 'set']:
            if type_name in result:
                result = result.replace(type_name, 'T')

        return result[:100]  # Truncate for comparison

    def find_patterns(self) -> List[Pattern]:
        """Find all duplicate and similar patterns."""
        patterns = []

        # Find patterns by name similarity
        name_patterns = self._find_name_patterns()
        patterns.extend(name_patterns)

        # Find patterns by decorator usage
        decorator_patterns = self._find_decorator_patterns()
        patterns.extend(decorator_patterns)

        # Find patterns by structural similarity
        structural_patterns = self._find_structural_patterns()
        patterns.extend(structural_patterns)

        # Store patterns
        self.patterns = {p.pattern_id: p for p in patterns}
        return patterns

    def _find_name_patterns(self) -> List[Pattern]:
        """Find patterns by normalized name."""
        patterns = []

        for normalized, sigs in self.signature_index.items():
            if len(sigs) < 2:
                continue

            # Cluster by similarity
            clusters = self._cluster_by_similarity(sigs)

            for cluster in clusters:
                if len(cluster) < 2:
                    continue

                avg_sim = self._calculate_cluster_similarity(cluster)

                if avg_sim >= self.similarity_threshold * 100:
                    pattern = Pattern(
                        pattern_id=hashlib.md5(normalized.encode()).hexdigest()[:8],
                        pattern_type='function',
                        occurrences=[f"{s.file}:{s.full_name}" for s in cluster],
                        similarity=avg_sim,
                        frequency=len(cluster),
                        files=list(set(s.file for s in cluster)),
                        signatures=cluster,
                        description=f"Similar functions: {cluster[0].name}"
                    )
                    patterns.append(pattern)

        return patterns

    def _find_decorator_patterns(self) -> List[Pattern]:
        """Find patterns by common decorator usage."""
        patterns = []

        for decorator, sigs in self.decorator_index.items():
            if len(sigs) < 2:
                continue

            pattern = Pattern(
                pattern_id=hashlib.md5(f"dec_{decorator}".encode()).hexdigest()[:8],
                pattern_type='decorator',
                occurrences=[f"{s.file}:{s.full_name}" for s in sigs],
                similarity=100.0,
                frequency=len(sigs),
                files=list(set(s.file for s in sigs)),
                signatures=sigs,
                description=f"Functions with @{decorator}"
            )
            patterns.append(pattern)

        return patterns

    def _find_structural_patterns(self) -> List[Pattern]:
        """Find patterns by structural similarity (body structure)."""
        # Group by body line count and return type
        structure_groups: Dict[str, List[FunctionSignature]] = defaultdict(list)

        for sigs in self.signature_index.values():
            for sig in sigs:
                key = f"lines:{sig.body_lines}_returns:{sig.returns or 'None'}"
                structure_groups[key].append(sig)

        patterns = []
        for key, sigs in structure_groups.items():
            if len(sigs) < 3:
                continue

            # Check if they have similar names
            name_groups: Dict[str, List[FunctionSignature]] = defaultdict(list)
            for sig in sigs:
                # Group by first word of function name
                first_word = sig.name.split('_')[0]
                name_groups[first_word].append(sig)

            for first_word, group in name_groups.items():
                if len(group) < 2:
                    continue

                avg_sim = self._calculate_cluster_similarity(group)
                if avg_sim >= 60:  # Lower threshold for structural patterns
                    pattern = Pattern(
                        pattern_id=hashlib.md5(f"struct_{key}_{first_word}".encode()).hexdigest()[:8],
                        pattern_type='logic_chain',
                        occurrences=[f"{s.file}:{s.full_name}" for s in group],
                        similarity=avg_sim,
                        frequency=len(group),
                        files=list(set(s.file for s in group)),
                        signatures=group,
                        description=f"Structural pattern: {first_word}* functions with {key}"
                    )
                    patterns.append(pattern)

        return patterns

    def _cluster_by_similarity(
        self,
        signatures: List[FunctionSignature]
    ) -> List[List[FunctionSignature]]:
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

                sim = self._compute_similarity_cached(
                    sig1.name, sig1.args, sig1.docstring or '', tuple(sig1.decorators),
                    sig2.name, sig2.args, sig2.docstring or '', tuple(sig2.decorators)
                )
                if sim >= self.similarity_threshold:
                    cluster.append(sig2)
                    used.add(j)

            clusters.append(cluster)

        return clusters

    @lru_cache(maxsize=1024)
    def _compute_similarity_cached(
        self,
        sig1_name: str,
        sig1_args: str,
        sig1_doc: str,
        sig1_dec: tuple,
        sig2_name: str,
        sig2_args: str,
        sig2_doc: str,
        sig2_dec: tuple
    ) -> float:
        """Cached similarity computation."""
        # Compare name
        name_sim = difflib.SequenceMatcher(None, sig1_name, sig2_name).ratio()

        # Compare args structure
        args1 = sig1_args.replace(' ', '')
        args2 = sig2_args.replace(' ', '')
        args_sim = difflib.SequenceMatcher(None, args1, args2).ratio()

        # Compare docstring keywords
        doc1 = sig1_doc.split()[:10]
        doc2 = sig2_doc.split()[:10]
        doc_sim = difflib.SequenceMatcher(None, doc1, doc2).ratio()

        # Compare decorators
        dec1 = set(sig1_dec)
        dec2 = set(sig2_dec)
        dec_sim = len(dec1 & dec2) / max(len(dec1 | dec2), 1)

        # Weighted average
        return (name_sim * 0.4 + args_sim * 0.3 + doc_sim * 0.2 + dec_sim * 0.1) * 100

    def _compute_similarity(
        self,
        sig1: FunctionSignature,
        sig2: FunctionSignature
    ) -> float:
        """Compute similarity between two signatures."""
        return self._compute_similarity_cached(
            sig1.name, sig1.args, sig1.docstring or '', tuple(sig1.decorators),
            sig2.name, sig2.args, sig2.docstring or '', tuple(sig2.decorators)
        )

    def _calculate_cluster_similarity(
        self,
        cluster: List[FunctionSignature]
    ) -> float:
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
            if f"{sig.file}:{sig.full_name}" in pattern.occurrences:
                if pattern.pattern_type == 'function':
                    annotations.append(
                        f"[PATTERN: {pattern.pattern_type} logic, "
                        f"freq: {pattern.frequency}, sim: {pattern.similarity:.0f}%]"
                    )
                    if pattern.frequency > 2:
                        similar = pattern.occurrences[:3]
                        annotations.append(
                            f"[SIMILAR: {', '.join(similar)}{'...' if len(pattern.occurrences) > 3 else ''}]"
                        )
                elif pattern.pattern_type == 'decorator':
                    annotations.append(
                        f"[DECORATOR: {pattern.description}]"
                    )

        return annotations

    def get_patterns_by_file(self, file_path: str) -> List[Pattern]:
        """Get all patterns that occur in a specific file."""
        return [
            p for p in self.patterns.values()
            if file_path in p.files
        ]

    def get_top_patterns(self, limit: int = 10) -> List[Pattern]:
        """Get top patterns by frequency and similarity."""
        sorted_patterns = sorted(
            self.patterns.values(),
            key=lambda p: (p.frequency, p.similarity),
            reverse=True
        )
        return sorted_patterns[:limit]

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of detected patterns."""
        by_type: Dict[str, int] = defaultdict(int)
        for p in self.patterns.values():
            by_type[p.pattern_type] += 1

        return {
            "total_patterns": len(self.patterns),
            "by_type": dict(by_type),
            "avg_frequency": (
                sum(p.frequency for p in self.patterns.values()) / len(self.patterns)
                if self.patterns else 0
            ),
            "avg_similarity": (
                sum(p.similarity for p in self.patterns.values()) / len(self.patterns)
                if self.patterns else 0
            ),
            "top_patterns": [p.to_dict() for p in self.get_top_patterns(5)]
        }
