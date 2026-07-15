"""
Entry point for the interactive Room Management CLI.

Run with:
    python main_cli.py
"""
import sys
import os

# Append src to sys.path to run cleanly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.frameworks.cli.cli_app import run_cli

if __name__ == "__main__":
    run_cli()
