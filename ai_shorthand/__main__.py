"""
Main entry point for running ai_shorthand as a module.

Usage:
    python -m ai_shorthand generate /path/to/codebase
    python -m ai_shorthand preview file.py
    python -m ai_shorthand stats /path/to/codebase
"""

from .cli import cli_main

if __name__ == '__main__':
    cli_main()
