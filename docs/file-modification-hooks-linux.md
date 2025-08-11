# File Modification Hooks in Linux

## Overview

File modification hooks in Linux are mechanisms that allow you to monitor and respond to file system changes in real-time. These hooks are essential for various use cases including:

- **Development workflows**: Auto-compilation, testing, and deployment
- **System administration**: Log monitoring, backup triggers, security auditing
- **Application monitoring**: Configuration file changes, data synchronization
- **CI/CD pipelines**: Automated builds and deployments

## Core Concepts

### What are File Hooks?

File hooks are event-driven mechanisms that trigger actions when specific file system events occur:

- **File creation** (`CREATE`)
- **File modification** (`MODIFY`)
- **File deletion** (`DELETE`)
- **File movement/renaming** (`MOVE`)
- **Directory changes** (`ISDIR` events)
- **Attribute changes** (`ATTRIB`)

### Event Types

```bash
# Common file system events
IN_CREATE        # File/directory created
IN_DELETE        # File/directory deleted
IN_MODIFY        # File modified
IN_MOVED_FROM    # File moved from location
IN_MOVED_TO      # File moved to location
IN_ATTRIB        # Metadata changed (permissions, timestamps)
IN_ACCESS        # File accessed
IN_CLOSE_WRITE   # File closed after writing
IN_CLOSE_NOWRITE # File closed without writing
```

## Implementation Methods

### 1. inotify (Linux Kernel Interface)

`inotify` is the native Linux kernel interface for file system monitoring.

#### Basic Usage

```bash
# Install inotify-tools
sudo apt-get install inotify-tools  # Debian/Ubuntu
sudo yum install inotify-tools      # RHEL/CentOS

# Monitor a directory for changes
inotifywait -m -r /path/to/directory

# Monitor specific events
inotifywait -m -e modify,create,delete /path/to/directory

# Execute command on file change
inotifywait -m -e modify /path/to/file && echo "File changed!"
```

#### Python Implementation

```python
import pyinotify
import os

class EventHandler(pyinotify.ProcessEvent):
    def process_IN_MODIFY(self, event):
        print(f"File {event.pathname} was modified")
    
    def process_IN_CREATE(self, event):
        print(f"File {event.pathname} was created")
    
    def process_IN_DELETE(self, event):
        print(f"File {event.pathname} was deleted")

# Setup watcher
wm = pyinotify.WatchManager()
handler = EventHandler()
notifier = pyinotify.Notifier(wm, handler)

# Add watch
wm.add_watch('/path/to/directory', pyinotify.ALL_EVENTS, rec=True)
notifier.loop()
```

### 2. fanotify (Advanced File System Monitoring)

`fanotify` provides more advanced capabilities including permission controls.

```c
#include <fanotify.h>
#include <fcntl.h>
#include <unistd.h>

int main() {
    int fan_fd = fanotify_init(FAN_CLOEXEC | FAN_CLASS_CONTENT | FAN_NONBLOCK,
                               O_RDONLY | O_LARGEFILE);
    
    fanotify_mark(fan_fd, FAN_MARK_ADD,
                  FAN_MODIFY | FAN_CLOSE_WRITE,
                  AT_SYMLINK_NOFOLLOW | AT_MARKDIR,
                  "/path/to/monitor");
    
    // Event processing loop
    // ...
}
```

### 3. Filesystem in Userspace (FUSE)

FUSE allows implementing custom file systems with hooks.

```python
from fuse import FUSE, FuseOSError, Operations
import os

class FileHookFS(Operations):
    def __init__(self, root):
        self.root = root
    
    def write(self, path, data, offset, fh):
        # Hook: Before writing
        print(f"Writing to {path}")
        
        # Perform actual write
        result = os.pwrite(fh, data, offset)
        
        # Hook: After writing
        print(f"Finished writing to {path}")
        return result

# Mount the filesystem
FUSE(FileHookFS("/source"), "/mount/point", foreground=True)
```

## Popular Tools and Frameworks

### 1. entr (Event Notify Test Runner)

Simple tool for running commands when files change.

```bash
# Install entr
sudo apt-get install entr

# Run tests when files change
find . -name "*.py" | entr python -m pytest

# Rebuild when source changes
find . -name "*.c" -o -name "*.h" | entr make
```

### 2. nodemon (Node.js)

Popular Node.js file watcher for development.

```javascript
// package.json
{
  "scripts": {
    "dev": "nodemon --watch src --ext js,ts --exec 'node dist/app.js'"
  }
}
```

### 3. watchdog (Python)

Cross-platform file system monitoring library.

```python
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class MyHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory:
            print(f"File {event.src_path} has been modified")
    
    def on_created(self, event):
        if not event.is_directory:
            print(f"File {event.src_path} has been created")

if __name__ == "__main__":
    event_handler = MyHandler()
    observer = Observer()
    observer.schedule(event_handler, path='/path/to/watch', recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
```

### 4. fswatch (Cross-platform)

Cross-platform file system monitoring tool.

```bash
# Install fswatch
brew install fswatch  # macOS
sudo apt-get install fswatch  # Ubuntu

# Monitor directory
fswatch -o /path/to/directory | xargs -n1 -I{} echo "Changed"

# Execute command on change
fswatch -o /path/to/directory | xargs -n1 -I{} make
```

## Advanced Patterns

### 1. Debouncing

Prevent excessive hook executions during rapid file changes.

```python
import asyncio
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class DebouncedHandler(FileSystemEventHandler):
    def __init__(self, delay=1.0):
        self.delay = delay
        self.timer = None
    
    def on_modified(self, event):
        if self.timer:
            self.timer.cancel()
        
        self.timer = asyncio.get_event_loop().call_later(
            self.delay, self._execute_hook, event.src_path
        )
    
    def _execute_hook(self, file_path):
        print(f"Executing hook for {file_path}")
        # Your hook logic here
```

### 2. Filtering

Implement intelligent filtering to avoid unnecessary processing.

```python
class FilteredHandler(FileSystemEventHandler):
    def __init__(self, patterns=None, ignore_patterns=None):
        self.patterns = patterns or ['*.py', '*.js']
        self.ignore_patterns = ignore_patterns or ['*.tmp', '*.log']
    
    def _should_process(self, file_path):
        # Check if file matches patterns
        import fnmatch
        filename = os.path.basename(file_path)
        
        # Check ignore patterns first
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return False
        
        # Check include patterns
        for pattern in self.patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        
        return False
    
    def on_modified(self, event):
        if not event.is_directory and self._should_process(event.src_path):
            print(f"Processing {event.src_path}")
```

### 3. Batch Processing

Group multiple file changes for efficient processing.

```python
import threading
import time
from collections import defaultdict

class BatchHandler(FileSystemEventHandler):
    def __init__(self, batch_delay=2.0):
        self.batch_delay = batch_delay
        self.pending_files = defaultdict(list)
        self.lock = threading.Lock()
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        with self.lock:
            self.pending_files[event.src_path].append(time.time())
        
        # Schedule batch processing
        threading.Timer(self.batch_delay, self._process_batch).start()
    
    def _process_batch(self):
        with self.lock:
            files_to_process = list(self.pending_files.keys())
            self.pending_files.clear()
        
        if files_to_process:
            print(f"Batch processing: {files_to_process}")
            # Your batch processing logic here
```

## Performance Considerations

### 1. Resource Usage

```bash
# Monitor inotify limits
cat /proc/sys/fs/inotify/max_user_watches
cat /proc/sys/fs/inotify/max_user_instances
cat /proc/sys/fs/inotify/max_queued_events

# Increase limits if needed
echo 524288 | sudo tee /proc/sys/fs/inotify/max_user_watches
```

### 2. Efficient Monitoring

```python
# Use recursive=False for large directories
observer.schedule(handler, path='/large/directory', recursive=False)

# Monitor specific subdirectories instead
for subdir in ['src', 'tests', 'docs']:
    observer.schedule(handler, path=f'/project/{subdir}', recursive=True)
```

### 3. Memory Management

```python
class MemoryEfficientHandler(FileSystemEventHandler):
    def __init__(self, max_files=1000):
        self.max_files = max_files
        self.file_timestamps = {}
    
    def on_modified(self, event):
        current_time = time.time()
        
        # Clean old entries
        if len(self.file_timestamps) > self.max_files:
            cutoff = current_time - 3600  # 1 hour
            self.file_timestamps = {
                k: v for k, v in self.file_timestamps.items() 
                if v > cutoff
            }
        
        # Update timestamp
        self.file_timestamps[event.src_path] = current_time
```

## Security Considerations

### 1. Permission Validation

```python
import os
import stat

class SecureHandler(FileSystemEventHandler):
    def _is_safe_file(self, file_path):
        try:
            # Check file permissions
            st = os.stat(file_path)
            if stat.S_ISLNK(st.st_mode):
                return False  # Don't follow symlinks
            
            # Check if file is writable by others
            if st.st_mode & stat.S_IWOTH:
                return False
            
            return True
        except OSError:
            return False
    
    def on_modified(self, event):
        if not self._is_safe_file(event.src_path):
            print(f"Unsafe file modification detected: {event.src_path}")
            return
        
        # Process safe file
        print(f"Processing safe file: {event.src_path}")
```

### 2. Path Validation

```python
import os
from pathlib import Path

class PathValidatedHandler(FileSystemEventHandler):
    def __init__(self, allowed_paths):
        self.allowed_paths = [Path(p).resolve() for p in allowed_paths]
    
    def _is_allowed_path(self, file_path):
        try:
            resolved_path = Path(file_path).resolve()
            return any(resolved_path.is_relative_to(allowed) 
                      for allowed in self.allowed_paths)
        except (ValueError, RuntimeError):
            return False
    
    def on_modified(self, event):
        if not self._is_allowed_path(event.src_path):
            print(f"Unauthorized file access: {event.src_path}")
            return
        
        # Process authorized file
        print(f"Processing authorized file: {event.src_path}")
```

## Best Practices

### 1. Error Handling

```python
class RobustHandler(FileSystemEventHandler):
    def on_modified(self, event):
        try:
            # Your hook logic
            self._process_file(event.src_path)
        except FileNotFoundError:
            print(f"File not found: {event.src_path}")
        except PermissionError:
            print(f"Permission denied: {event.src_path}")
        except Exception as e:
            print(f"Unexpected error processing {event.src_path}: {e}")
    
    def _process_file(self, file_path):
        # Your actual processing logic
        pass
```

### 2. Logging

```python
import logging

class LoggedHandler(FileSystemEventHandler):
    def __init__(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('file_hooks.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def on_modified(self, event):
        self.logger.info(f"File modified: {event.src_path}")
        # Your processing logic
```

### 3. Configuration Management

```python
import yaml
from dataclasses import dataclass

@dataclass
class HookConfig:
    watch_paths: list
    file_patterns: list
    ignore_patterns: list
    debounce_delay: float
    batch_delay: float

class ConfigurableHandler(FileSystemEventHandler):
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        self.config = HookConfig(**config_data)
```

## Use Cases and Examples

### 1. Development Workflow

```python
# Auto-compile TypeScript on change
class TypeScriptHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith('.ts'):
            import subprocess
            subprocess.run(['tsc', event.src_path])
```

### 2. Backup Trigger

```python
# Trigger backup on important file changes
class BackupHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if 'config' in event.src_path or 'database' in event.src_path:
            import subprocess
            subprocess.run(['./backup.sh', event.src_path])
```

### 3. Security Monitoring

```python
# Monitor sensitive files for unauthorized changes
class SecurityHandler(FileSystemEventHandler):
    def __init__(self, sensitive_files):
        self.sensitive_files = set(sensitive_files)
    
    def on_modified(self, event):
        if event.src_path in self.sensitive_files:
            import subprocess
            subprocess.run(['./alert.sh', 'Unauthorized file modification', event.src_path])
```

## Troubleshooting

### Common Issues

1. **Too many open files**: Increase inotify limits
2. **Permission denied**: Check file permissions and user privileges
3. **Performance issues**: Use filtering and debouncing
4. **Memory leaks**: Implement proper cleanup in handlers

### Debugging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('file_hooks')

class DebugHandler(FileSystemEventHandler):
    def on_any_event(self, event):
        logger.debug(f"Event: {event.event_type} on {event.src_path}")
```

## Conclusion

File modification hooks in Linux provide powerful capabilities for building reactive systems. Choose the appropriate method based on your requirements:

- **inotify**: Native Linux solution, good performance
- **fanotify**: Advanced features, permission controls
- **FUSE**: Custom file system implementation
- **Third-party tools**: Cross-platform, feature-rich solutions

Always consider performance, security, and error handling when implementing file hooks in production systems.
