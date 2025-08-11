#!/usr/bin/env python3
"""
Text2Markdown CLI - Command line interface for text to markdown conversion
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from text2markdown.main import main

if __name__ == "__main__":
    main()
