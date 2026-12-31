#!/usr/bin/env python3
"""Entry point for the CLI without installing the package."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from connect_four.cli import main

if __name__ == "__main__":
    sys.exit(main())
