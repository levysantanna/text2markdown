# File Modification Hook Examples

This directory contains practical examples of file modification hooks in Linux, demonstrating various approaches and best practices.

## Examples Overview

### 1. Python File Hook Example (`file_hook_example.py`)

A comprehensive Python implementation using the `watchdog` library with multiple handler types:

- **DebouncedHandler**: Prevents excessive executions during rapid file changes
- **BatchHandler**: Groups multiple file changes for efficient processing
- **MemoryEfficientHandler**: Manages memory usage to prevent leaks

#### Features:
- Configuration management with YAML files
- File pattern filtering (include/exclude)
- Security validation (permissions, symlinks)
- Error handling and logging
- Multiple handler strategies

#### Usage:

```bash
# Install dependencies
pip install -r requirements.txt

# Basic usage (monitor current directory)
python file_hook_example.py

# Monitor specific directory
python file_hook_example.py --path /path/to/watch

# Use different handler type
python file_hook_example.py --handler batch --path /path/to/watch

# Use custom configuration
python file_hook_example.py --config config.yaml

# Monitor recursively
python file_hook_example.py --recursive --path /path/to/watch
```

#### Handler Types:

1. **debounced** (default): Waits for file changes to settle before executing hooks
2. **batch**: Groups multiple file changes and processes them together
3. **memory**: Efficient memory management for long-running monitoring

### 2. Shell Script Example (`simple_file_monitor.sh`)

A bash script using `inotify-tools` for basic file monitoring:

#### Features:
- Automatic dependency installation
- Colored output for different event types
- Event logging
- Process management (start/stop/status)
- Backup functionality for important files

#### Usage:

```bash
# Make executable (if needed)
chmod +x simple_file_monitor.sh

# Start monitoring current directory
./simple_file_monitor.sh start

# Start monitoring specific directory
./simple_file_monitor.sh start /path/to/watch

# Stop monitoring
./simple_file_monitor.sh stop

# Check status
./simple_file_monitor.sh status

# Show recent events
./simple_file_monitor.sh events

# Show help
./simple_file_monitor.sh help
```

### 3. Configuration Example (`config.yaml`)

A comprehensive configuration file demonstrating various options:

- File patterns for monitoring
- Security settings
- Performance tuning
- Notification settings
- Database integration
- Retention policies

## Quick Start

### Prerequisites

1. **For Python example:**
   ```bash
   pip install watchdog PyYAML
   ```

2. **For Shell script:**
   ```bash
   # The script will automatically install inotify-tools if needed
   # Or install manually:
   sudo apt-get install inotify-tools  # Debian/Ubuntu
   sudo yum install inotify-tools      # RHEL/CentOS
   ```

### Basic Usage

1. **Start Python monitoring:**
   ```bash
   cd examples
   python file_hook_example.py --path /tmp/test
   ```

2. **Start Shell monitoring:**
   ```bash
   cd examples
   ./simple_file_monitor.sh start /tmp/test
   ```

3. **Test file changes:**
   ```bash
   # In another terminal
   echo "test" > /tmp/test/file.txt
   touch /tmp/test/newfile.py
   rm /tmp/test/file.txt
   ```

## Configuration

### Python Configuration

The Python example supports configuration via YAML files. See `config.yaml` for all available options:

```yaml
# Basic configuration
watch_paths: ["."]
file_patterns: ["*.py", "*.txt", "*.md"]
ignore_patterns: ["*.tmp", "*.log", "__pycache__/*"]
debounce_delay: 1.0
batch_delay: 2.0
max_files: 1000
log_level: "INFO"
```

### Shell Script Configuration

The shell script uses environment variables and command-line arguments:

```bash
# Environment variables
export WATCH_DIR="/path/to/watch"
export LOG_FILE="custom_monitor.log"
export TEMP_DIR="/tmp/custom_monitor"

# Command-line usage
./simple_file_monitor.sh start /path/to/watch
```

## Advanced Usage

### Custom Hook Actions

You can extend the Python example to add custom actions:

```python
class CustomHandler(BaseHandler):
    def _process_file(self, file_path: str):
        # Your custom logic here
        if file_path.endswith('.py'):
            subprocess.run(['python', '-m', 'pylint', file_path])
        elif file_path.endswith('.js'):
            subprocess.run(['eslint', file_path])
```

### Integration with CI/CD

Use file hooks in your CI/CD pipeline:

```bash
# Monitor source code and trigger builds
python file_hook_example.py --path /src --config ci_config.yaml

# Monitor configuration files and restart services
./simple_file_monitor.sh start /etc/myapp
```

### Security Monitoring

Monitor sensitive files for unauthorized changes:

```python
class SecurityHandler(BaseHandler):
    def __init__(self, sensitive_files):
        self.sensitive_files = set(sensitive_files)
    
    def on_modified(self, event):
        if event.src_path in self.sensitive_files:
            # Send alert
            subprocess.run(['./alert.sh', event.src_path])
```

## Troubleshooting

### Common Issues

1. **Permission denied:**
   ```bash
   # Check file permissions
   ls -la /path/to/watch
   
   # Run with appropriate permissions
   sudo python file_hook_example.py --path /etc
   ```

2. **Too many open files:**
   ```bash
   # Check inotify limits
   cat /proc/sys/fs/inotify/max_user_watches
   
   # Increase limits
   echo 524288 | sudo tee /proc/sys/fs/inotify/max_user_watches
   ```

3. **Performance issues:**
   - Use filtering to reduce unnecessary processing
   - Implement debouncing for rapid changes
   - Monitor specific subdirectories instead of entire trees

### Debugging

1. **Enable debug logging:**
   ```bash
   python file_hook_example.py --config debug_config.yaml
   ```

2. **Check log files:**
   ```bash
   tail -f file_hooks.log
   tail -f file_monitor.log
   ```

3. **Monitor system resources:**
   ```bash
   # Check inotify usage
   cat /proc/sys/fs/inotify/max_user_instances
   cat /proc/sys/fs/inotify/max_queued_events
   ```

## Best Practices

1. **Use appropriate patterns:**
   - Include only necessary file types
   - Exclude temporary and cache files
   - Use specific paths instead of broad patterns

2. **Implement error handling:**
   - Catch and log exceptions
   - Graceful degradation on errors
   - Retry mechanisms for transient failures

3. **Monitor performance:**
   - Track memory usage
   - Monitor CPU usage
   - Clean up old entries periodically

4. **Security considerations:**
   - Validate file paths
   - Check file permissions
   - Don't follow symlinks by default
   - Limit access to sensitive directories

5. **Logging and monitoring:**
   - Use structured logging
   - Implement log rotation
   - Monitor hook execution times
   - Alert on failures

## Contributing

To add new examples or improve existing ones:

1. Follow the existing code structure
2. Add appropriate error handling
3. Include configuration examples
4. Update this README with usage instructions
5. Test on different Linux distributions

## License

These examples are provided under the same license as the main project.
