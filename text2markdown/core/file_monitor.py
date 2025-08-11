"""
File monitoring system using inotify for real-time synchronization
"""

import logging
import os
import time
import threading
from pathlib import Path
from typing import List, Callable, Optional, Dict, Set
from collections import defaultdict
import fnmatch

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileSystemEvent
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False
    logging.warning("Watchdog not available, using fallback monitoring")

from ..utils.config import FileMonitorConfig


class FileChangeHandler(FileSystemEventHandler):
    """
    Handler for file system events
    """
    
    def __init__(self, config: FileMonitorConfig, callback: Callable[[str, str], None]):
        self.config = config
        self.callback = callback
        self.logger = logging.getLogger(__name__)
        self.pending_files: Dict[str, float] = {}
        self.lock = threading.Lock()
        
        # Start debounce thread
        self.debounce_thread = threading.Thread(target=self._debounce_worker, daemon=True)
        self.debounce_thread.start()
    
    def on_created(self, event: FileSystemEvent):
        """Handle file creation events"""
        if not event.is_directory and self._should_process(event.src_path):
            self._schedule_processing(event.src_path, "created")
    
    def on_modified(self, event: FileSystemEvent):
        """Handle file modification events"""
        if not event.is_directory and self._should_process(event.src_path):
            self._schedule_processing(event.src_path, "modified")
    
    def on_deleted(self, event: FileSystemEvent):
        """Handle file deletion events"""
        if not event.is_directory and self._should_process(event.src_path):
            self._schedule_processing(event.src_path, "deleted")
    
    def on_moved(self, event: FileSystemEvent):
        """Handle file move/rename events"""
        if not event.is_directory:
            if self._should_process(event.src_path):
                self._schedule_processing(event.src_path, "moved_from")
            if hasattr(event, 'dest_path') and self._should_process(event.dest_path):
                self._schedule_processing(event.dest_path, "moved_to")
    
    def _should_process(self, file_path: str) -> bool:
        """Check if file should be processed based on patterns"""
        filename = os.path.basename(file_path)
        
        # Check ignore patterns first
        for pattern in self.config.ignore_patterns:
            if fnmatch.fnmatch(filename, pattern):
                self.logger.debug(f"Ignoring {file_path} (matches ignore pattern: {pattern})")
                return False
        
        # Check include patterns
        for pattern in self.config.file_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        
        self.logger.debug(f"Skipping {file_path} (no pattern match)")
        return False
    
    def _schedule_processing(self, file_path: str, event_type: str):
        """Schedule file for processing with debouncing"""
        with self.lock:
            self.pending_files[file_path] = time.time()
            self.logger.debug(f"Scheduled {file_path} for processing ({event_type})")
    
    def _debounce_worker(self):
        """Worker thread for debouncing file changes"""
        while True:
            time.sleep(0.1)  # Check every 100ms
            
            current_time = time.time()
            files_to_process = []
            
            with self.lock:
                for file_path, schedule_time in list(self.pending_files.items()):
                    if current_time - schedule_time >= self.config.debounce_delay:
                        files_to_process.append(file_path)
                        del self.pending_files[file_path]
            
            # Process files
            for file_path in files_to_process:
                try:
                    self.callback(file_path, "modified")
                except Exception as e:
                    self.logger.error(f"Error processing {file_path}: {e}")


class FileMonitor:
    """
    File monitoring system using inotify
    """
    
    def __init__(self, config: FileMonitorConfig, callback: Callable[[str, str], None]):
        self.config = config
        self.callback = callback
        self.logger = logging.getLogger(__name__)
        self.observer = None
        self.handler = None
        self.is_running = False
        self.watched_paths: Set[str] = set()
        
        if not WATCHDOG_AVAILABLE:
            self.logger.warning("Using fallback file monitoring")
    
    def start(self):
        """Start file monitoring"""
        if self.is_running:
            self.logger.warning("File monitor is already running")
            return
        
        if not WATCHDOG_AVAILABLE:
            self._start_fallback_monitoring()
            return
        
        try:
            self.observer = Observer()
            self.handler = FileChangeHandler(self.config, self.callback)
            
            # Add watches for configured paths
            for path in self.config.watch_paths:
                if os.path.exists(path):
                    self.observer.schedule(
                        self.handler,
                        path,
                        recursive=self.config.recursive
                    )
                    self.watched_paths.add(path)
                    self.logger.info(f"Started monitoring: {path}")
                else:
                    self.logger.warning(f"Path does not exist: {path}")
            
            self.observer.start()
            self.is_running = True
            self.logger.info("File monitoring started")
            
        except Exception as e:
            self.logger.error(f"Failed to start file monitoring: {e}")
            raise
    
    def stop(self):
        """Stop file monitoring"""
        if not self.is_running:
            return
        
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join()
            
            self.is_running = False
            self.logger.info("File monitoring stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping file monitoring: {e}")
    
    def add_watch(self, path: str):
        """Add a new path to monitor"""
        if not self.is_running or not WATCHDOG_AVAILABLE:
            return
        
        if path in self.watched_paths:
            return
        
        if os.path.exists(path):
            self.observer.schedule(
                self.handler,
                path,
                recursive=self.config.recursive
            )
            self.watched_paths.add(path)
            self.logger.info(f"Added watch: {path}")
        else:
            self.logger.warning(f"Cannot watch non-existent path: {path}")
    
    def remove_watch(self, path: str):
        """Remove a path from monitoring"""
        if not self.is_running or not WATCHDOG_AVAILABLE:
            return
        
        if path in self.watched_paths:
            # Note: watchdog doesn't provide direct remove_watch
            # This would require recreating the observer
            self.logger.warning(f"Remove watch not implemented for: {path}")
    
    def _start_fallback_monitoring(self):
        """Fallback monitoring using polling"""
        self.logger.info("Starting fallback file monitoring (polling)")
        self.is_running = True
        
        def poll_worker():
            last_modified = {}
            
            while self.is_running:
                try:
                    for path in self.config.watch_paths:
                        if not os.path.exists(path):
                            continue
                        
                        for root, dirs, files in os.walk(path):
                            for file in files:
                                file_path = os.path.join(root, file)
                                
                                if not self._should_process(file_path):
                                    continue
                                
                                try:
                                    mtime = os.path.getmtime(file_path)
                                    if file_path not in last_modified or mtime > last_modified[file_path]:
                                        last_modified[file_path] = mtime
                                        self.callback(file_path, "modified")
                                except OSError:
                                    continue
                    
                    time.sleep(2)  # Poll every 2 seconds
                    
                except Exception as e:
                    self.logger.error(f"Error in fallback monitoring: {e}")
                    time.sleep(5)
        
        self.fallback_thread = threading.Thread(target=poll_worker, daemon=True)
        self.fallback_thread.start()
    
    def _should_process(self, file_path: str) -> bool:
        """Check if file should be processed"""
        filename = os.path.basename(file_path)
        
        # Check ignore patterns
        for pattern in self.config.ignore_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return False
        
        # Check include patterns
        for pattern in self.config.file_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        
        return False


class FileSyncManager:
    """
    High-level file synchronization manager
    """
    
    def __init__(self, config: FileMonitorConfig, converter_callback: Callable[[str], None]):
        self.config = config
        self.converter_callback = converter_callback
        self.logger = logging.getLogger(__name__)
        self.monitor = FileMonitor(config, self._on_file_change)
        self.sync_stats = {
            "files_processed": 0,
            "errors": 0,
            "last_sync": None
        }
    
    def start(self):
        """Start file synchronization"""
        self.logger.info("Starting file synchronization")
        self.monitor.start()
    
    def stop(self):
        """Stop file synchronization"""
        self.logger.info("Stopping file synchronization")
        self.monitor.stop()
    
    def _on_file_change(self, file_path: str, event_type: str):
        """Handle file change events"""
        try:
            self.logger.info(f"File change detected: {file_path} ({event_type})")
            
            if event_type in ["created", "modified", "moved_to"]:
                self.converter_callback(file_path)
                self.sync_stats["files_processed"] += 1
            elif event_type in ["deleted", "moved_from"]:
                # Handle file deletion if needed
                self.logger.info(f"File deleted/moved: {file_path}")
            
            self.sync_stats["last_sync"] = time.time()
            
        except Exception as e:
            self.logger.error(f"Error handling file change {file_path}: {e}")
            self.sync_stats["errors"] += 1
    
    def get_stats(self) -> Dict:
        """Get synchronization statistics"""
        return self.sync_stats.copy()
    
    def add_watch_path(self, path: str):
        """Add a new path to watch"""
        self.monitor.add_watch(path)
    
    def remove_watch_path(self, path: str):
        """Remove a path from watching"""
        self.monitor.remove_watch(path)
