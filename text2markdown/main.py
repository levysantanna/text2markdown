"""
Main Text2Markdown application
"""

import argparse
import logging
import os
import sys
import signal
import time
from pathlib import Path
from typing import Optional, List

from .core.converter import TextToMarkdownConverter
from .core.file_monitor import FileSyncManager
from .utils.config import Config
from .utils.html_generator import HTMLGenerator
from .utils.menu_generator import MenuGenerator
from .ui.qt_interface import create_markdown_viewer, run_markdown_viewer


class Text2MarkdownApp:
    """Main application class"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = Config.from_file(config_path) if config_path else Config()
        self.logger = self._setup_logging()
        
        # Initialize components
        self.converter = TextToMarkdownConverter(self.config.ai)
        self.html_generator = HTMLGenerator(self.config.output)
        self.menu_generator = MenuGenerator(self.config.output)
        self.file_sync = None
        
        # State
        self.is_running = False
        self.qt_viewer = None
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.config.log_file),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)
    
    def start(self, input_dir: str, output_dir: Optional[str] = None, start_qt: bool = False):
        """Start the application"""
        try:
            self.logger.info("Starting Text2Markdown application")
            
            # Setup directories
            if output_dir is None:
                output_dir = os.path.join(os.path.dirname(input_dir), self.config.output.markdown_dir)
            
            markdown_dir = output_dir
            html_dir = os.path.join(os.path.dirname(output_dir), self.config.output.html_dir)
            
            # Create directories
            os.makedirs(markdown_dir, exist_ok=True)
            if self.config.output.create_html:
                os.makedirs(html_dir, exist_ok=True)
            
            # Initial conversion of existing files
            self._convert_existing_files(input_dir, markdown_dir)
            
            # Generate menu
            if self.config.output.create_menu:
                self.menu_generator.generate_menu_file(markdown_dir, self.config.output.menu_filename)
            
            # Generate HTML if enabled
            if self.config.output.create_html:
                self.html_generator.batch_generate_html(markdown_dir, html_dir, self.config.output.html_template)
            
            # Setup file monitoring
            self._setup_file_monitoring(input_dir, markdown_dir, html_dir)
            
            # Start Qt viewer if requested
            if start_qt:
                self._start_qt_viewer(markdown_dir)
            
            self.is_running = True
            self.logger.info("Text2Markdown application started successfully")
            
            # Keep running
            try:
                while self.is_running:
                    time.sleep(1)
            except KeyboardInterrupt:
                self.logger.info("Received keyboard interrupt")
                self.stop()
            
        except Exception as e:
            self.logger.error(f"Error starting application: {e}")
            raise
    
    def _convert_existing_files(self, input_dir: str, markdown_dir: str):
        """Convert existing text files to markdown"""
        self.logger.info(f"Converting existing files from {input_dir}")
        
        text_files = []
        for root, dirs, files in os.walk(input_dir):
            for file in files:
                if file.endswith('.txt'):
                    text_files.append(os.path.join(root, file))
        
        if text_files:
            results = self.converter.batch_convert(text_files, markdown_dir)
            self.logger.info(f"Converted {len(results)} files")
        else:
            self.logger.info("No text files found for conversion")
    
    def _setup_file_monitoring(self, input_dir: str, markdown_dir: str, html_dir: str):
        """Setup file monitoring for real-time synchronization"""
        # Update config with input directory
        self.config.file_monitor.watch_paths = [input_dir]
        
        # Create file sync manager
        self.file_sync = FileSyncManager(
            self.config.file_monitor,
            lambda file_path: self._on_file_change(file_path, markdown_dir, html_dir)
        )
        
        # Start monitoring
        self.file_sync.start()
        self.logger.info(f"Started monitoring {input_dir}")
    
    def _on_file_change(self, file_path: str, markdown_dir: str, html_dir: str):
        """Handle file change events"""
        try:
            self.logger.info(f"Processing file change: {file_path}")
            
            # Convert to markdown
            filename = os.path.basename(file_path)
            name_without_ext = os.path.splitext(filename)[0]
            markdown_file = os.path.join(markdown_dir, f"{name_without_ext}.md")
            
            result = self.converter.convert_file(file_path, markdown_file)
            
            if result.ai_enhanced:
                self.logger.info(f"AI-enhanced conversion: {file_path}")
            
            # Update menu
            if self.config.output.create_menu:
                self.menu_generator.update_menu_if_needed(markdown_dir, self.config.output.menu_filename)
            
            # Generate HTML if enabled
            if self.config.output.create_html:
                html_file = os.path.join(html_dir, f"{name_without_ext}.html")
                self.html_generator.generate_html_file(markdown_file, html_file, self.config.output.html_template)
                
                # Update HTML index
                self.html_generator.generate_index_html([], html_dir)
            
            self.logger.info(f"Successfully processed: {file_path}")
            
        except Exception as e:
            self.logger.error(f"Error processing file change {file_path}: {e}")
    
    def _start_qt_viewer(self, markdown_dir: str):
        """Start Qt viewer in a separate thread"""
        try:
            import threading
            
            def start_viewer():
                try:
                    run_markdown_viewer(self.config.ui, markdown_dir)
                except Exception as e:
                    self.logger.error(f"Error starting Qt viewer: {e}")
            
            viewer_thread = threading.Thread(target=start_viewer, daemon=True)
            viewer_thread.start()
            
            self.logger.info("Qt viewer started")
            
        except Exception as e:
            self.logger.error(f"Failed to start Qt viewer: {e}")
    
    def stop(self):
        """Stop the application"""
        self.logger.info("Stopping Text2Markdown application")
        
        if self.file_sync:
            self.file_sync.stop()
        
        self.is_running = False
        self.logger.info("Text2Markdown application stopped")
    
    def get_stats(self) -> dict:
        """Get application statistics"""
        stats = {
            "running": self.is_running,
            "config": {
                "ai_model": self.config.ai.model_name,
                "watch_paths": self.config.file_monitor.watch_paths,
                "output_dirs": {
                    "markdown": self.config.output.markdown_dir,
                    "html": self.config.output.html_dir
                }
            }
        }
        
        if self.file_sync:
            stats["sync_stats"] = self.file_sync.get_stats()
        
        return stats


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Text2Markdown - AI-powered text to markdown conversion with real-time sync"
    )
    
    parser.add_argument(
        "input_dir",
        help="Directory containing text files to convert"
    )
    
    parser.add_argument(
        "--output-dir",
        help="Output directory for markdown files (default: ../markdown)"
    )
    
    parser.add_argument(
        "--config",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--qt",
        action="store_true",
        help="Start Qt viewer interface"
    )
    
    parser.add_argument(
        "--no-html",
        action="store_true",
        help="Disable HTML generation"
    )
    
    parser.add_argument(
        "--no-menu",
        action="store_true",
        help="Disable menu generation"
    )
    
    parser.add_argument(
        "--model",
        help="AI model to use for enhancement"
    )
    
    parser.add_argument(
        "--watch-only",
        action="store_true",
        help="Only watch for changes, don't convert existing files"
    )
    
    args = parser.parse_args()
    
    # Validate input directory
    if not os.path.exists(args.input_dir):
        print(f"Error: Input directory does not exist: {args.input_dir}")
        sys.exit(1)
    
    if not os.path.isdir(args.input_dir):
        print(f"Error: Input path is not a directory: {args.input_dir}")
        sys.exit(1)
    
    # Create and configure app
    app = Text2MarkdownApp(args.config)
    
    # Override config with command line arguments
    if args.no_html:
        app.config.output.create_html = False
    
    if args.no_menu:
        app.config.output.create_menu = False
    
    if args.model:
        app.config.ai.model_name = args.model
    
    # Start application
    try:
        app.start(args.input_dir, args.output_dir, args.qt)
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
