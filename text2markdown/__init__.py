"""
Text2Markdown - AI-powered text to markdown conversion with real-time synchronization

A comprehensive system that monitors text files and converts them to markdown
with AI assistance, providing both Qt interface and web browser support.
"""

__version__ = "1.0.0"
__author__ = "Text2Markdown Team"
__description__ = "AI-powered text to markdown conversion with real-time sync"

from .core.converter import TextToMarkdownConverter
from .core.file_monitor import FileMonitor
from .ui.qt_interface import MarkdownViewer
from .utils.config import Config

__all__ = [
    "TextToMarkdownConverter",
    "FileMonitor", 
    "MarkdownViewer",
    "Config"
]
