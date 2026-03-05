"""
Parallel Indexer - High-performance indexing for massive codebases.

Features:
- Parallel file processing
- Incremental caching
- Chunked analysis for 1M+ LOC
- Memory-efficient streaming
"""

import os
import json
import pickle
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Iterator, Tuple
from dataclasses import dataclass, field
from concurrent.futures import ProcessPoolExecutor, as_completed, ThreadPoolExecutor
import multiprocessing
from collections import defaultdict
import time

from .file_discovery import FileDiscovery, FileInfo
from .ast_parser import ASTParser, FunctionSignature, ClassSignature
from .pattern_scanner import PatternScanner, Pattern
from .shorthand_generator import ShorthandGenerator, ShorthandConfig


@dataclass
class IndexConfig:
    """Configuration for parallel indexing."""
    max_workers: int = None  # Auto-detect CPU count
    chunk_size: int = 100  # Files per chunk
    cache_enabled: bool = True
    cache_dir: str = ".ai_shorthand_cache"
    memory_limit_mb: int = 4096  # 4GB default
    incremental: bool = True
    batch_size: int = 1000  # Files per batch for massive codebases


@dataclass
class CodebaseIndex:
    """Indexed codebase data."""
    total_files: int
    total_lines: int
    total_functions: int
    total_classes: int
    signatures: List[FunctionSignature]
    patterns: List[Pattern]
    shorthands: Dict[str, str]
    file_hashes: Dict[str, str]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_functions": self.total_functions,
            "total_classes": self.total_classes,
            "patterns": [p.to_dict() for p in self.patterns],
            "metadata": self.metadata
        }


class ParallelIndexer:
    """High-performance parallel indexer for large codebases."""

    def __init__(self, config: IndexConfig = None):
        self.config = config or IndexConfig()
        if not self.config.max_workers:
            self.config.max_workers = multiprocessing.cpu_count() or 4

        self.cache_dir = Path(self.config.cache_dir)
        self.discovery = FileDiscovery()
        self.parser = ASTParser()
        self.generator = ShorthandGenerator()
        self.pattern_scanner = PatternScanner()

        if self.config.cache_enabled:
            self.cache_dir.mkdir(exist_ok=True)

    def _compute_file_hash(self, file_path: Path) -> str:
        """Compute SHA-256 hash of file."""
        hasher = hashlib.sha256()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except (OSError, IOError):
            return ""

    def _load_cache(self, cache_file: Path) -> Optional[Any]:
        """Load cached data."""
        if cache_file.exists():
            try:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except (pickle.PickleError, OSError):
                pass
        return None

    def _save_cache(self, cache_file: Path, data: Any) -> None:
        """Save data to cache."""
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
        except (pickle.PickleError, OSError):
            pass

    def _is_cache_valid(
        self,
        file_path: Path,
        cached_hash: str
    ) -> bool:
        """Check if cached data is still valid."""
        if not self.config.incremental:
            return False

        current_hash = self._compute_file_hash(file_path)
        return current_hash == cached_hash

    def _process_file_chunk(
        self,
        file_infos: List[FileInfo],
        level: int = 2
    ) -> Dict[str, Any]:
        """Process a chunk of files."""
        results = {
            "signatures": [],
            "shorthands": {},
            "file_hashes": {},
            "errors": []
        }

        generator = ShorthandGenerator(ShorthandConfig(level=level))

        for file_info in file_infos:
            try:
                # Check cache
                cache_file = self.cache_dir / f"{hash(file_info.path)}.pkl"
                cached_hash = self._compute_file_hash(file_info.path)

                if self._is_cache_valid(file_info.path, cached_hash):
                    cached = self._load_cache(cache_file)
                    if cached:
                        results["signatures"].extend(cached.get("signatures", []))
                        results["shorthands"].update(cached.get("shorthands", {}))
                        results["file_hashes"][str(file_info.path)] = cached_hash
                        continue

                # Parse file
                if not self.parser.parse_file(file_info.path):
                    results["errors"].append(str(file_info.path))
                    continue

                # Get signatures
                sigs = self.parser.get_all_signatures()
                results["signatures"].extend(sigs)

                # Generate shorthand
                shorthand, _ = generator.generate_file(file_info.path)
                results["shorthands"][str(file_info.path)] = shorthand
                results["file_hashes"][str(file_info.path)] = cached_hash

                # Cache results
                self._save_cache(cache_file, {
                    "signatures": sigs,
                    "shorthands": {str(file_info.path): shorthand}
                })

            except Exception as e:
                results["errors"].append(f"{file_info.path}: {e}")

        return results

    def index_codebase(
        self,
        directory: Path,
        progress_callback=None
    ) -> CodebaseIndex:
        """
        Index entire codebase in parallel.

        Args:
            directory: Root directory
            progress_callback: Callback(current, total)

        Returns:
            CodebaseIndex with all indexed data
        """
        start_time = time.time()

        # Discover files
        files = self.discovery.find_files(directory)
        total_files = len(files)

        if total_files == 0:
            return CodebaseIndex(
                total_files=0,
                total_lines=0,
                total_functions=0,
                total_classes=0,
                signatures=[],
                patterns=[],
                shorthands={},
                file_hashes={}
            )

        # Process in chunks
        all_signatures = []
        all_shorthands = {}
        all_hashes = {}
        errors = []

        chunks = [
            files[i:i + self.config.chunk_size]
            for i in range(0, total_files, self.config.chunk_size)
        ]

        completed = 0
        with ProcessPoolExecutor(max_workers=self.config.max_workers) as executor:
            future_to_chunk = {
                executor.submit(self._process_file_chunk, chunk): chunk
                for chunk in chunks
            }

            for future in as_completed(future_to_chunk):
                try:
                    result = future.result()
                    all_signatures.extend(result["signatures"])
                    all_shorthands.update(result["shorthands"])
                    all_hashes.update(result["file_hashes"])
                    errors.extend(result["errors"])

                    completed += len(result["signatures"])
                    if progress_callback:
                        progress_callback(completed, total_files)

                except Exception as e:
                    errors.append(f"Chunk processing error: {e}")

        # Detect patterns
        self.pattern_scanner.index_signatures(all_signatures)
        patterns = self.pattern_scanner.find_patterns()

        # Build index
        elapsed = time.time() - start_time

        index = CodebaseIndex(
            total_files=total_files,
            total_lines=sum(f.lines for f in files),
            total_functions=len(all_signatures),
            total_classes=len(set(s.class_name for s in all_signatures if s.class_name)),
            signatures=all_signatures,
            patterns=patterns,
            shorthands=all_shorthands,
            file_hashes=all_hashes,
            metadata={
                "directory": str(directory),
                "indexing_time": elapsed,
                "files_per_second": total_files / elapsed if elapsed > 0 else 0,
                "errors": len(errors),
                "cache_hits": total_files - len([e for e in errors if "cache" not in e.lower()])
            }
        )

        # Save master index
        self._save_cache(self.cache_dir / "master_index.pkl", index)

        return index

    def index_massive_codebase(
        self,
        directory: Path,
        progress_callback=None
    ) -> Iterator[CodebaseIndex]:
        """
        Index massive codebases (1M+ LOC) in batches.

        Yields partial indexes for streaming processing.

        Args:
            directory: Root directory
            progress_callback: Callback(batch, total_batches)

        Yields:
            CodebaseIndex for each batch
        """
        files = self.discovery.find_files(directory)
        total_files = len(files)
        total_batches = (total_files + self.config.batch_size - 1) // self.config.batch_size

        for i in range(0, total_files, self.config.batch_size):
            batch_files = files[i:i + self.config.batch_size]
            current_batch = (i // self.config.batch_size) + 1

            if progress_callback:
                progress_callback(current_batch, total_batches)

            # Process batch
            result = self._process_file_chunk(batch_files)

            # Detect patterns for batch
            self.pattern_scanner.index_signatures(result["signatures"])
            patterns = self.pattern_scanner.find_patterns()

            yield CodebaseIndex(
                total_files=len(batch_files),
                total_lines=sum(f.lines for f in batch_files),
                total_functions=len(result["signatures"]),
                total_classes=len(set(s.class_name for s in result["signatures"] if s.class_name)),
                signatures=result["signatures"],
                patterns=patterns,
                shorthands=result["shorthands"],
                file_hashes=result["file_hashes"],
                metadata={
                    "batch": current_batch,
                    "total_batches": total_batches
                }
            )

    def merge_indexes(
        self,
        indexes: List[CodebaseIndex]
    ) -> CodebaseIndex:
        """Merge multiple indexes into one."""
        all_signatures = []
        all_shorthands = {}
        all_hashes = {}
        all_patterns = []

        for index in indexes:
            all_signatures.extend(index.signatures)
            all_shorthands.update(index.shorthands)
            all_hashes.update(index.file_hashes)
            all_patterns.extend(index.patterns)

        # Deduplicate patterns
        unique_patterns = {p.pattern_id: p for p in all_patterns}.values()

        return CodebaseIndex(
            total_files=sum(i.total_files for i in indexes),
            total_lines=sum(i.total_lines for i in indexes),
            total_functions=len(all_signatures),
            total_classes=len(set(s.class_name for s in all_signatures if s.class_name)),
            signatures=all_signatures,
            patterns=list(unique_patterns),
            shorthands=all_shorthands,
            file_hashes=all_hashes,
            metadata={
                "merged_from": len(indexes)
            }
        )

    def get_index_stats(self, index: CodebaseIndex) -> Dict[str, Any]:
        """Get statistics about indexed codebase."""
        by_file: Dict[str, int] = defaultdict(int)
        for sig in index.signatures:
            by_file[sig.file] += 1

        top_files = sorted(by_file.items(), key=lambda x: x[1], reverse=True)[:10]

        pattern_types: Dict[str, int] = defaultdict(int)
        for p in index.patterns:
            pattern_types[p.pattern_type] += 1

        return {
            "total_files": index.total_files,
            "total_lines": index.total_lines,
            "total_functions": index.total_functions,
            "total_classes": index.total_classes,
            "total_patterns": len(index.patterns),
            "pattern_types": dict(pattern_types),
            "top_files": top_files,
            "avg_functions_per_file": index.total_functions / index.total_files if index.total_files else 0,
            "indexing_metadata": index.metadata
        }

    def clear_cache(self) -> None:
        """Clear all cached data."""
        if self.cache_dir.exists():
            for file in self.cache_dir.glob("*.pkl"):
                file.unlink()

    def load_index(self) -> Optional[CodebaseIndex]:
        """Load previously saved index."""
        return self._load_cache(self.cache_dir / "master_index.pkl")
