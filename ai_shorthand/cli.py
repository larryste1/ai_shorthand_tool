"""
CLI Interface for AI Shorthand Tool.
"""

import click
import sys
from pathlib import Path
from typing import Optional
import time

from .file_discovery import FileDiscovery, FileInfo
from .ast_parser import ASTParser
from .pattern_scanner import PatternScanner
from .shorthand_generator import ShorthandGenerator, ShorthandConfig
from .duplication_detector import DuplicationDetector
from .layered_output import LayeredOutput, LayerConfig
from .code_intelligence import CodeIntelligence, AIConfig
from .parallel_indexer import ParallelIndexer, IndexConfig
from .debug_intelligence import DebugIntelligence
from .reasoning_assistant import reasoning as reasoning_command


@click.group()
@click.version_option(version='2.0.0')
def main():
    """AI Shorthand Tool v2.0 - Compress codebases 10-20x with AI intelligence."""
    pass


# Add reasoning assistant commands
main.add_command(reasoning_command)


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--output', '-o',
    type=click.Path(file_okay=False, dir_okay=True),
    default='./shorthand_output',
    help='Output directory for generated files'
)
@click.option(
    '--level', '-l',
    type=click.IntRange(1, 3),
    default=2,
    help='Shorthand level: 1=signatures, 2=structure+doc, 3=semantic+patterns'
)
@click.option(
    '--extensions', '-e',
    multiple=True,
    default=['.py'],
    help='File extensions to process (default: .py)'
)
@click.option(
    '--exclude', '-x',
    multiple=True,
    default=['__pycache__', 'node_modules', '.git', 'venv'],
    help='Directories to exclude'
)
@click.option(
    '--max-files', '-m',
    type=int,
    default=None,
    help='Maximum number of files to process'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose output'
)
def generate(directory, output, level, extensions, exclude, max_files, verbose):
    """Generate shorthand for a codebase."""
    start_time = time.time()

    directory = Path(directory).resolve()
    output_dir = Path(output).resolve()

    click.echo(f"🔍 Scanning: {directory}")
    click.echo(f"📁 Output: {output_dir}")
    click.echo(f"📊 Level: {level}")

    # Discover files
    discovery = FileDiscovery(
        extensions=set(extensions),
        exclude_dirs=set(exclude)
    )

    try:
        files = discovery.find_files(directory)
    except FileNotFoundError as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)

    if max_files:
        files = files[:max_files]

    click.echo(f"📄 Found {len(files)} files")

    if not files:
        click.echo("⚠️  No files to process")
        sys.exit(0)

    # Generate shorthands
    config = ShorthandConfig(level=level)
    generator = ShorthandGenerator(config)

    click.echo("⚙️  Generating shorthands...")

    shorthands = {}
    metrics = {}

    for i, file_info in enumerate(files, 1):
        if verbose:
            click.echo(f"  [{i}/{len(files)}] {file_info.relative_path}")

        shorthand, file_metrics = generator.generate_file(file_info.path)
        shorthands[str(file_info.path)] = shorthand
        metrics[str(file_info.path)] = file_metrics

    # Finalize pattern detection
    click.echo("🔍 Detecting patterns...")
    patterns = generator.finalize_patterns()

    # Generate layered output
    click.echo("📝 Generating layered output...")
    output_config = LayerConfig()
    output_generator = LayeredOutput(output_config)

    output_paths = output_generator.generate_all(
        files=files,
        shorthands=shorthands,
        metrics=metrics,
        patterns=patterns,
        output_dir=output_dir
    )

    # Generate duplication report
    click.echo("📊 Analyzing duplication...")
    detector = DuplicationDetector(generator.pattern_scanner)
    all_signatures = generator.all_signatures
    report = detector.analyze_patterns(all_signatures)

    report_path = output_dir / "duplication_report.md"
    detector.export_report(report, report_path, format="markdown")

    # Summary
    elapsed = time.time() - start_time
    total_original = sum(f.lines for f in files)
    total_shorthand = sum(
        len(s.split('\n')) for s in shorthands.values()
    )
    compression = (1 - total_shorthand / total_original) * 100 if total_original else 0

    click.echo("")
    click.echo("✅ Generation Complete!")
    click.echo("")
    click.echo(f"📊 Statistics:")
    click.echo(f"   Files processed: {len(files)}")
    click.echo(f"   Original lines: {total_original:,}")
    click.echo(f"   Shorthand lines: {total_shorthand:,}")
    click.echo(f"   Compression: {compression:.1f}%")
    click.echo(f"   Patterns detected: {len(patterns)}")
    click.echo(f"   Duplication rate: {report.duplication_rate:.1f}%")
    click.echo(f"   Time elapsed: {elapsed:.2f}s")
    click.echo("")
    click.echo(f"📁 Output files:")
    for layer_name, path in output_paths.items():
        if isinstance(path, Path):
            if path.is_dir():
                file_count = len(list(path.glob('*')))
                click.echo(f"   {layer_name}: {path}/ ({file_count} files)")
            else:
                click.echo(f"   {layer_name}: {path}")

    click.echo("")
    click.echo(f"💡 Tip: View repo overview with: cat {output_paths['overview']}")


@main.command()
@click.argument('file_path', type=click.Path(exists=True, file_okay=True, dir_okay=False))
@click.option(
    '--level', '-l',
    type=click.IntRange(1, 3),
    default=2,
    help='Shorthand level'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    default=None,
    help='Output file (default: stdout)'
)
def preview(file_path, level, output):
    """Preview shorthand for a single file."""
    file_path = Path(file_path).resolve()

    config = ShorthandConfig(level=level)
    generator = ShorthandGenerator(config)

    shorthand, metrics = generator.generate_file(file_path)

    if not shorthand:
        click.echo("❌ Failed to generate shorthand", err=True)
        sys.exit(1)

    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(shorthand)
        click.echo(f"✅ Shorthand written to: {output_path}")
    else:
        click.echo(shorthand)

    # Show metrics in stderr
    click.echo(
        f"\n📊 Compression: {metrics.get('compression', 0):.1f}% "
        f"({metrics.get('original_lines', 0)} → {metrics.get('shorthand_lines', 0)} lines)",
        err=True
    )


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--extensions', '-e',
    multiple=True,
    default=['.py'],
    help='File extensions to analyze'
)
@click.option(
    '--exclude', '-x',
    multiple=True,
    default=['__pycache__', 'node_modules', '.git', 'venv'],
    help='Directories to exclude'
)
@click.option(
    '--format', '-f',
    type=click.Choice(['text', 'json', 'markdown']),
    default='text',
    help='Output format'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    default=None,
    help='Output file (default: stdout)'
)
def stats(directory, extensions, exclude, format, output):
    """Show codebase statistics."""
    directory = Path(directory).resolve()

    # Discover files
    discovery = FileDiscovery(
        extensions=set(extensions),
        exclude_dirs=set(exclude)
    )

    files = discovery.find_files(directory)
    summary = discovery.get_summary(files)

    # Parse files for more stats
    parser = ASTParser()
    total_functions = 0
    total_classes = 0

    for file_info in files:
        if parser.parse_file(file_info.path):
            total_functions += len(parser.functions)
            total_classes += len(parser.classes)

    # Format output
    if format == 'json':
        import json
        output_content = json.dumps({
            **summary,
            "total_functions": total_functions,
            "total_classes": total_classes
        }, indent=2)
    elif format == 'markdown':
        lines = [
            "# Codebase Statistics",
            "",
            f"- **Total Files:** {summary['total_files']}",
            f"- **Total Lines:** {summary['total_lines']:,}",
            f"- **Total Size:** {summary['total_size'] / 1024:.1f} KB",
            f"- **Total Functions:** {total_functions}",
            f"- **Total Classes:** {total_classes}",
            "",
            "## By Extension",
            "",
        ]
        for ext, count in summary.get('by_extension', {}).items():
            lines.append(f"- **{ext}:** {count}")
        output_content = '\n'.join(lines)
    else:
        lines = [
            "Codebase Statistics",
            "=" * 40,
            f"Total Files:     {summary['total_files']}",
            f"Total Lines:     {summary['total_lines']:,}",
            f"Total Size:      {summary['total_size'] / 1024:.1f} KB",
            f"Total Functions: {total_functions}",
            f"Total Classes:   {total_classes}",
            "",
            "By Extension:",
        ]
        for ext, count in summary.get('by_extension', {}).items():
            lines.append(f"  {ext}: {count}")
        output_content = '\n'.join(lines)

    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output_content)
        click.echo(f"✅ Statistics written to: {output_path}")
    else:
        click.echo(output_content)


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--extensions', '-e',
    multiple=True,
    default=['.py'],
    help='File extensions to analyze'
)
@click.option(
    '--exclude', '-x',
    multiple=True,
    default=['__pycache__', 'node_modules', '.git', 'venv'],
    help='Directories to exclude'
)
@click.option(
    '--threshold', '-t',
    type=float,
    default=0.7,
    help='Similarity threshold (0-1)'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    default='./duplication_report.md',
    help='Output file for report'
)
@click.option(
    '--format', '-f',
    type=click.Choice(['text', 'json', 'markdown']),
    default='markdown',
    help='Report format'
)
def duplicates(directory, extensions, exclude, threshold, output, format):
    """Analyze code duplication."""
    directory = Path(directory).resolve()

    # Discover files
    discovery = FileDiscovery(
        extensions=set(extensions),
        exclude_dirs=set(exclude)
    )

    files = discovery.find_files(directory)
    click.echo(f"📄 Analyzing {len(files)} files for duplication...")

    # Parse all files
    parser = ASTParser()
    all_signatures = []

    for file_info in files:
        if parser.parse_file(file_info.path):
            all_signatures.extend(parser.get_all_signatures())

    click.echo(f"🔍 Found {len(all_signatures)} functions")

    # Detect duplication
    detector = DuplicationDetector(PatternScanner(similarity_threshold=threshold))
    report = detector.analyze_patterns(all_signatures)

    # Export report
    output_path = Path(output)
    detector.export_report(report, output_path, format=format)

    click.echo("")
    click.echo("✅ Duplication Analysis Complete!")
    click.echo("")
    click.echo(f"📊 Results:")
    click.echo(f"   Duplication rate: {report.duplication_rate:.1f}%")
    click.echo(f"   Patterns found: {report.duplicate_patterns}")
    click.echo(f"   Estimated waste: {report.estimated_waste} lines")
    click.echo("")
    click.echo(f"📁 Report: {output_path}")

    if report.recommendations:
        click.echo("")
        click.echo("💡 Top Recommendations:")
        for rec in report.recommendations[:3]:
            click.echo(f"   {rec}")


@main.command()
@click.argument('query', type=str)
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--extensions', '-e',
    multiple=True,
    default=['.py'],
    help='File extensions to search'
)
@click.option(
    '--limit', '-n',
    type=int,
    default=10,
    help='Maximum results'
)
def search(query, directory, extensions, limit):
    """Search for functions by name pattern."""
    directory = Path(directory).resolve()

    # Discover files
    discovery = FileDiscovery(extensions=set(extensions))
    files = discovery.find_files(directory)

    # Parse and search
    parser = ASTParser()
    results = []

    query_lower = query.lower()

    for file_info in files:
        if parser.parse_file(file_info.path):
            for func in parser.functions:
                if query_lower in func.name.lower():
                    results.append({
                        'file': str(file_info.relative_path),
                        'name': func.full_name,
                        'line': func.line,
                        'args': func.args,
                        'docstring': (func.docstring or '').split('\n')[0][:100]
                    })

    # Sort by name match quality
    results.sort(key=lambda x: x['name'].lower().count(query_lower), reverse=True)
    results = results[:limit]

    if not results:
        click.echo(f"No functions found matching '{query}'")
        return

    click.echo(f"Found {len(results)} functions matching '{query}':")
    click.echo("")

    for r in results:
        click.echo(f"📍 {r['file']}:{r['line']}")
        click.echo(f"   def {r['name']}({r['args'][:50]}{'...' if len(r['args']) > 50 else ''})")
        if r['docstring']:
            click.echo(f"   \"\"\"{r['docstring']}...\"\"\"")
        click.echo("")


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--output', '-o',
    type=click.Path(),
    default='./intelligence_report.md',
    help='Output file for intelligence report'
)
@click.option(
    '--provider', '-p',
    type=click.Choice(['ollama', 'openrouter', 'claude']),
    default='ollama',
    help='AI provider (default: ollama)'
)
@click.option(
    '--model', '-m',
    type=str,
    default='qwen2.5-coder:7b',
    help='AI model to use'
)
@click.option(
    '--parallel/--no-parallel',
    default=True,
    help='Enable parallel processing'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose output'
)
def intelligence(directory, output, provider, model, parallel, verbose):
    """Generate AI intelligence report with bug predictions and feature suggestions."""
    click.echo(f"🧠 AI Intelligence Analysis: {directory}")
    click.echo(f"🤖 Provider: {provider}, Model: {model}")

    start_time = time.time()

    # Index codebase
    indexer = ParallelIndexer(IndexConfig())
    files = indexer.discovery.find_files(Path(directory))

    if not files:
        click.echo("⚠️  No files found")
        sys.exit(1)

    click.echo(f"📄 Indexing {len(files)} files...")

    # Generate shorthands and signatures
    generator = ShorthandGenerator()
    all_signatures = []
    shorthands = {}

    for i, file_info in enumerate(files, 1):
        if verbose:
            click.echo(f"  [{i}/{len(files)}] {file_info.relative_path}")

        if generator.parser.parse_file(file_info.path):
            all_signatures.extend(generator.parser.get_all_signatures())
            shorthand, _ = generator.generate_file(file_info.path)
            shorthands[str(file_info.path)] = shorthand

    # Detect patterns
    pattern_scanner = PatternScanner()
    pattern_scanner.index_signatures(all_signatures)
    patterns = pattern_scanner.find_patterns()

    click.echo("🔍 Analyzing with AI...")

    # AI Intelligence
    ai_config = AIConfig(provider=provider, model=model)
    intelligence = CodeIntelligence(ai_config)
    debug_intel = DebugIntelligence(ai_config)

    # Generate semantic summaries (sample)
    sample_files = [(str(f.path), "", shorthands.get(str(f.path), ""))
                    for f in files[:10]]  # First 10 files

    # Bug predictions
    bugs = intelligence.predict_bugs(all_signatures, patterns)
    click.echo(f"🐛 Bug predictions: {len(bugs)}")

    # Feature suggestions
    features = intelligence.suggest_features(
        "",
        "\n".join(list(shorthands.values())[:5]),
        "Improve this codebase"
    )
    click.echo(f"💡 Feature suggestions: {len(features)}")

    # Code smells
    smells = debug_intel.detect_code_smells(all_signatures, patterns)
    click.echo(f"👃 Code smells: {len(smells)}")

    # Generate report
    report = intelligence.get_intelligence_report({}, bugs, features)

    # Add code smells
    report += "\n\n## Code Smells\n\n"
    for smell in smells[:10]:
        report += f"- **{smell.smell_type.replace('_', ' ').title()}** ({smell.severity}): {smell.location}\n"
        report += f"  - {smell.description}\n"
        report += f"  - {smell.suggestion}\n\n"

    # Save report
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report)

    elapsed = time.time() - start_time
    click.echo("")
    click.echo("✅ Intelligence Report Generated!")
    click.echo(f"📁 Report: {output_path}")
    click.echo(f"⏱️  Time: {elapsed:.2f}s")


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--output', '-o',
    type=click.Path(),
    default='./debug_report.md',
    help='Output file for debug report'
)
@click.option(
    '--provider', '-p',
    type=click.Choice(['ollama', 'openrouter', 'claude']),
    default='ollama',
    help='AI provider'
)
@click.option(
    '--model', '-m',
    type=str,
    default='qwen2.5-coder:7b',
    help='AI model'
)
def debug(directory, output, provider, model):
    """Analyze codebase for bugs and generate refactoring plan."""
    click.echo(f"🔍 Debug Analysis: {directory}")

    # Index codebase
    discovery = FileDiscovery()
    files = discovery.find_files(Path(directory))

    if not files:
        click.echo("⚠️  No files found")
        sys.exit(1)

    click.echo(f"📄 Analyzing {len(files)} files...")

    # Parse files
    parser = ASTParser()
    all_signatures = []

    for file_info in files:
        if parser.parse_file(file_info.path):
            all_signatures.extend(parser.get_all_signatures())

    # Detect patterns
    pattern_scanner = PatternScanner()
    pattern_scanner.index_signatures(all_signatures)
    patterns = pattern_scanner.find_patterns()

    # Debug intelligence
    ai_config = AIConfig(provider=provider, model=model)
    debug_intel = DebugIntelligence(ai_config)

    click.echo("🤖 Running AI bug detection...")
    bugs = debug_intel.analyze_for_bugs(all_signatures, patterns)

    click.echo("👃 Detecting code smells...")
    smells = debug_intel.detect_code_smells(all_signatures, patterns)

    # Generate refactoring plan
    plan = debug_intel.generate_refactoring_plan(smells, bugs)

    # Save report
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(plan)

    click.echo("")
    click.echo("✅ Debug Analysis Complete!")
    click.echo(f"📊 Bugs found: {len(bugs)}")
    click.echo(f"📊 Code smells: {len(smells)}")
    click.echo(f"📁 Report: {output_path}")


@main.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option(
    '--cache-dir', '-c',
    type=click.Path(),
    default='.ai_shorthand_cache',
    help='Cache directory'
)
@click.option(
    '--workers', '-w',
    type=int,
    default=None,
    help='Number of parallel workers'
)
@click.option(
    '--clear-cache',
    is_flag=True,
    help='Clear cache before indexing'
)
def index(directory, cache_dir, workers, clear_cache):
    """Create parallel index for large codebases (1M+ LOC support)."""
    click.echo(f"📚 Indexing codebase: {directory}")

    config = IndexConfig(
        max_workers=workers,
        cache_dir=cache_dir
    )

    indexer = ParallelIndexer(config)

    if clear_cache:
        click.echo("🗑️  Clearing cache...")
        indexer.clear_cache()

    # Check for existing cache
    cached_index = indexer.load_index()
    if cached_index and config.incremental:
        click.echo("✅ Found cached index, skipping...")
        stats = indexer.get_index_stats(cached_index)
        click.echo(f"📊 Files: {stats['total_files']}")
        click.echo(f"📊 Functions: {stats['total_functions']}")
        click.echo(f"📊 Patterns: {stats['total_patterns']}")
        return

    # Index with progress
    def progress(current, total):
        pct = (current / total * 100) if total > 0 else 0
        click.echo(f"\r  Progress: {current}/{total} ({pct:.1f}%)", nl=False)

    index_result = indexer.index_codebase(Path(directory), progress_callback=progress)

    click.echo("")
    click.echo("")
    click.echo("✅ Indexing Complete!")

    stats = indexer.get_index_stats(index_result)
    click.echo(f"📊 Statistics:")
    click.echo(f"   Files: {stats['total_files']}")
    click.echo(f"   Lines: {stats['total_lines']:,}")
    click.echo(f"   Functions: {stats['total_functions']}")
    click.echo(f"   Classes: {stats['total_classes']}")
    click.echo(f"   Patterns: {stats['total_patterns']}")
    click.echo(f"   Indexing time: {stats['indexing_metadata'].get('indexing_time', 0):.2f}s")
    click.echo(f"   Files/sec: {stats['indexing_metadata'].get('files_per_second', 0):.1f}")
    click.echo(f"   Cache: {cache_dir}/")


def cli_main():
    """Main entry point."""
    main()


if __name__ == '__main__':
    cli_main()
