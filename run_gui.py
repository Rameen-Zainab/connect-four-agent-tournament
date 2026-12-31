#!/usr/bin/env python3
"""Entry point for the modern web GUI (opens in the browser).

The Tkinter GUI in src/connect_four/gui.py remains as an offline fallback:
    python -m connect_four.gui   (with src on PYTHONPATH)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from connect_four.web_gui import main

if __name__ == "__main__":
    main()
