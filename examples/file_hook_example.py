#!/usr/bin/env python3
"""
File Modification Hook Example

This script demonstrates various patterns for implementing file modification hooks
in Linux using the watchdog library. It includes examples of:

1. Basic file monitoring
2. Debouncing to prevent excessive executions
3. Filtering files by pattern
4. Batch processing multiple changes
5. Security validation
6. Error handling and logging

Usage:
    python file_hook_example.py [--path /path/to/watch] [--config config.yaml]
"""

import argparse
import asyncio
import fnmatch
import logging
import os
import threading
import time
import yaml
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


@dataclass
class HookConfig:
    """Configuration for file hooks"""
    watch_paths: List[str]
    file_patterns: List[str]
    ignore_patterns: List[str]
    debounce_delay: float
    batch_delay: float
    max_files: int
    log_level: str


class BaseHandler(FileSystemEventHandler):
    """Base handler with common functionality"""
    
    def __init__(self, config: HookConfig):
        self.config = config
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('file_hooks.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def _should_process(self, file_path: str) -> bool:
        """Check if file should be processed based on patterns"""
        filename = os.path.basename(file_path)
        
        # Check ignore patterns first
        for pattern in self.config.ignore_patterns:
            if fnmatch.fnmatch(filename, pattern):
                self.logger.debug(f"Ignoring {file_path} (matches {pattern})")
                return False
        
        # Check include patterns
        for pattern in self.config.file_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        
        self.logger.debug(f"Skipping {file_path} (no pattern match)")
        return False
    
    def _is_safe_file(self, file_path: str) -> bool:
        """Validate file security"""
        try:
            st = os.stat(file_path)
            if os.path.islink(file_path):
                self.logger.warning(f"Symlink detected: {file_path}")
                return False
            
            # Check if file is writable by others
            if st.st_mode & 0o002:  # S_IWOTH
                self.logger.warning(f"File writable by others: {file_path}")
                return False
            
            return True
        except OSError as e:
            self.logger.error(f"Error checking file {file_path}: {e}")
            return False


class DebouncedHandler(BaseHandler):
    """Handler with debouncing to prevent excessive executions"""
    
    def __init__(self, config: HookConfig):
        super().__init__(config)
        self.timers = {}
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        if not self._is_safe_file(event.src_path):
            return
        
        # Cancel existing timer for this file
        if event.src_path in self.timers:
            self.timers[event.src_path].cancel()
        
        # Create new timer
        timer = threading.Timer(
            self.config.debounce_delay,
            self._execute_hook,
            args=[event.src_path]
        )
        self.timers[event.src_path] = timer
        timer.start()
        
        self.logger.info(f"Scheduled hook for {event.src_path}")
    
    def _execute_hook(self, file_path: str):
        """Execute the actual hook logic"""
        try:
            self.logger.info(f"Executing hook for {file_path}")
            # Your hook logic here
            self._process_file(file_path)
        except Exception as e:
            self.logger.error(f"Error executing hook for {file_path}: {e}")
        finally:
            # Clean up timer
            if file_path in self.timers:
                del self.timers[file_path]
    
    def _process_file(self, file_path: str):
        """Process the modified file"""
        # Example: Print file info
        try:
            stat = os.stat(file_path)
            self.logger.info(f"File {file_path} - Size: {stat.st_size} bytes, "
                           f"Modified: {time.ctime(stat.st_mtime)}")
        except OSError as e:
            self.logger.error(f"Error getting file info for {file_path}: {e}")


class BatchHandler(BaseHandler):
    """Handler that batches multiple file changes"""
    
    def __init__(self, config: HookConfig):
        super().__init__(config)
        self.pending_files = defaultdict(list)
        self.lock = threading.Lock()
        self.batch_timer = None
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        if not self._is_safe_file(event.src_path):
            return
        
        with self.lock:
            self.pending_files[event.src_path].append(time.time())
        
        # Schedule batch processing
        if self.batch_timer:
            self.batch_timer.cancel()
        
        self.batch_timer = threading.Timer(
            self.config.batch_delay,
            self._process_batch
        )
        self.batch_timer.start()
        
        self.logger.debug(f"Added {event.src_path} to batch")
    
    def _process_batch(self):
        """Process all pending files in a batch"""
        with self.lock:
            files_to_process = list(self.pending_files.keys())
            self.pending_files.clear()
        
        if files_to_process:
            self.logger.info(f"Batch processing {len(files_to_process)} files: {files_to_process}")
            try:
                self._process_files_batch(files_to_process)
            except Exception as e:
                self.logger.error(f"Error in batch processing: {e}")
    
    def _process_files_batch(self, file_paths: List[str]):
        """Process multiple files in a batch"""
        # Example: Process all files together
        total_size = 0
        for file_path in file_paths:
            try:
                stat = os.stat(file_path)
                total_size += stat.st_size
            except OSError as e:
                self.logger.error(f"Error getting file info for {file_path}: {e}")
        
        self.logger.info(f"Batch processed {len(file_paths)} files, "
                        f"total size: {total_size} bytes")


class MemoryEfficientHandler(BaseHandler):
    """Handler with memory management to prevent leaks"""
    
    def __init__(self, config: HookConfig):
        super().__init__(config)
        self.file_timestamps = {}
        self.last_cleanup = time.time()
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        if not self._is_safe_file(event.src_path):
            return
        
        current_time = time.time()
        
        # Clean old entries periodically
        if (len(self.file_timestamps) > self.config.max_files or 
            current_time - self.last_cleanup > 3600):  # 1 hour
            self._cleanup_old_entries(current_time)
        
        # Update timestamp
        self.file_timestamps[event.src_path] = current_time
        
        self.logger.info(f"File modified: {event.src_path}")
        self._process_file(event.src_path)
    
    def _cleanup_old_entries(self, current_time: float):
        """Remove old entries to prevent memory leaks"""
        cutoff = current_time - 3600  # 1 hour
        old_count = len(self.file_timestamps)
        
        self.file_timestamps = {
            k: v for k, v in self.file_timestamps.items() 
            if v > cutoff
        }
        
        new_count = len(self.file_timestamps)
        self.last_cleanup = current_time
        
        self.logger.info(f"Cleaned up {old_count - new_count} old entries")
    
    def _process_file(self, file_path: str):
        """Process the modified file"""
        try:
            stat = os.stat(file_path)
            self.logger.info(f"Processing {file_path} - Size: {stat.st_size} bytes")
        except OSError as e:
            self.logger.error(f"Error processing {file_path}: {e}")


def load_config(config_path: Optional[str]) -> HookConfig:
    """Load configuration from file or use defaults"""
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        return HookConfig(**config_data)
    else:
        # Default configuration
        return HookConfig(
            watch_paths=['.'],
            file_patterns=['*.py', '*.txt', '*.md'],
            ignore_patterns=['*.tmp', '*.log', '__pycache__/*'],
            debounce_delay=1.0,
            batch_delay=2.0,
            max_files=1000,
            log_level='INFO'
        )


def main():
    """Main function to run the file hook example"""
    parser = argparse.ArgumentParser(description='File Modification Hook Example')
    parser.add_argument('--path', default='.', help='Path to watch (default: current directory)')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--handler', choices=['debounced', 'batch', 'memory'], 
                       default='debounced', help='Handler type to use')
    parser.add_argument('--recursive', action='store_true', 
                       help='Watch directories recursively')
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    config.watch_paths = [args.path]
    
    # Create handler based on type
    if args.handler == 'debounced':
        handler = DebouncedHandler(config)
    elif args.handler == 'batch':
        handler = BatchHandler(config)
    elif args.handler == 'memory':
        handler = MemoryEfficientHandler(config)
    else:
        raise ValueError(f"Unknown handler type: {args.handler}")
    
    # Setup observer
    observer = Observer()
    observer.schedule(handler, path=args.path, recursive=args.recursive)
    
    print(f"Starting file hook monitoring on {args.path}")
    print(f"Handler type: {args.handler}")
    print(f"File patterns: {config.file_patterns}")
    print(f"Ignore patterns: {config.ignore_patterns}")
    print("Press Ctrl+C to stop")
    
    try:
        observer.start()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping file hook monitoring...")
        observer.stop()
        observer.join()
        print("Monitoring stopped")


if __name__ == "__main__":
    main()
