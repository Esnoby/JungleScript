#!/usr/bin/env python3
"""
JungleScript (بیشه) - Main Entry Point
Usage:
    python main.py examples/01_elephant_growth.jungle
    python main.py examples/01_elephant_growth.jungle --tokens --ast --symbols --weather Foggy
    python main.py --demo
    python main.py --repl
"""

import sys
from junglescript.cli import main

if __name__ == "__main__":
    sys.exit(main())
