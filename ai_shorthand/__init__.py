"""
AI Shorthand Tool - Compress codebases 10-20x while preserving structure.

This tool generates AI-optimized code shorthand with pattern detection
and duplication analysis. Now with AI-powered intelligence features.
"""

__version__ = '2.0.0'
__author__ = 'AI Shorthand Team'

from .file_discovery import FileDiscovery, FileInfo
from .ast_parser import ASTParser, FunctionSignature, ClassSignature
from .pattern_scanner import PatternScanner, Pattern
from .shorthand_generator import ShorthandGenerator, ShorthandConfig
from .duplication_detector import DuplicationDetector, DuplicationReport
from .layered_output import LayeredOutput, LayerConfig
from .code_intelligence import CodeIntelligence, AIConfig, CodeInsight, SemanticSummary
from .parallel_indexer import ParallelIndexer, IndexConfig, CodebaseIndex
from .debug_intelligence import DebugIntelligence, DebugSession, CodeSmell
from .reasoning_assistant import reasoning as reasoning_assistant, generate_tot_template, generate_swarm_template

__all__ = [
    # File Discovery
    'FileDiscovery',
    'FileInfo',
    
    # AST Parser
    'ASTParser',
    'FunctionSignature',
    'ClassSignature',
    
    # Pattern Scanner
    'PatternScanner',
    'Pattern',
    
    # Shorthand Generator
    'ShorthandGenerator',
    'ShorthandConfig',
    
    # Duplication Detector
    'DuplicationDetector',
    'DuplicationReport',
    
    # Layered Output
    'LayeredOutput',
    'LayerConfig',
    
    # AI Intelligence (NEW in v2.0)
    'CodeIntelligence',
    'AIConfig',
    'CodeInsight',
    'SemanticSummary',
    
    # Parallel Indexer (NEW in v2.0)
    'ParallelIndexer',
    'IndexConfig',
    'CodebaseIndex',
    
    # Debug Intelligence (NEW in v2.0)
    'DebugIntelligence',
    'DebugSession',
    'CodeSmell',
    
    # Reasoning Assistant (NEW in v2.1)
    'reasoning_assistant',
    'generate_tot_template',
    'generate_swarm_template',
]
