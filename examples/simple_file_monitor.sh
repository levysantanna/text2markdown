#!/bin/bash

# Simple File Monitor Script
# This script demonstrates basic file modification hooks using Linux utilities

set -e

# Configuration
WATCH_DIR="${1:-.}"
LOG_FILE="file_monitor.log"
TEMP_DIR="/tmp/file_monitor"
PID_FILE="$TEMP_DIR/monitor.pid"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_debug() {
    echo -e "${BLUE}[DEBUG]${NC} $1"
}

# Function to log events
log_event() {
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] $1" >> "$LOG_FILE"
}

# Function to check if inotify-tools is installed
check_dependencies() {
    print_status "Checking dependencies..."
    
    if ! command -v inotifywait &> /dev/null; then
        print_error "inotify-tools is not installed"
        print_status "Installing inotify-tools..."
        
        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y inotify-tools
        elif command -v yum &> /dev/null; then
            sudo yum install -y inotify-tools
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y inotify-tools
        elif command -v pacman &> /dev/null; then
            sudo pacman -S inotify-tools
        else
            print_error "Could not install inotify-tools. Please install it manually."
            exit 1
        fi
    fi
    
    print_status "Dependencies check completed"
}

# Function to setup monitoring environment
setup_monitoring() {
    print_status "Setting up monitoring environment..."
    
    # Create temp directory
    mkdir -p "$TEMP_DIR"
    
    # Create log file if it doesn't exist
    touch "$LOG_FILE"
    
    # Check if monitoring is already running
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            print_warning "File monitor is already running (PID: $pid)"
            read -p "Do you want to stop it? (y/N): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                stop_monitoring
            else
                exit 0
            fi
        else
            print_warning "Removing stale PID file"
            rm -f "$PID_FILE"
        fi
    fi
    
    print_status "Monitoring environment setup completed"
}

# Function to handle file events
handle_file_event() {
    local event_type="$1"
    local file_path="$2"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    case "$event_type" in
        "MODIFY")
            print_status "File modified: $file_path"
            log_event "MODIFY: $file_path"
            
            # Example: Trigger backup for important files
            if [[ "$file_path" == *".conf" ]] || [[ "$file_path" == *".yaml" ]]; then
                print_warning "Configuration file changed: $file_path"
                # backup_file "$file_path"
            fi
            ;;
        
        "CREATE")
            print_status "File created: $file_path"
            log_event "CREATE: $file_path"
            ;;
        
        "DELETE")
            print_status "File deleted: $file_path"
            log_event "DELETE: $file_path"
            ;;
        
        "MOVE")
            print_status "File moved: $file_path"
            log_event "MOVE: $file_path"
            ;;
        
        "ATTRIB")
            print_debug "File attributes changed: $file_path"
            log_event "ATTRIB: $file_path"
            ;;
        
        *)
            print_debug "Unknown event: $event_type on $file_path"
            log_event "UNKNOWN: $event_type - $file_path"
            ;;
    esac
}

# Function to backup a file
backup_file() {
    local file_path="$1"
    local backup_dir="$TEMP_DIR/backups"
    local backup_file="$backup_dir/$(basename "$file_path").$(date +%Y%m%d_%H%M%S).bak"
    
    mkdir -p "$backup_dir"
    
    if cp "$file_path" "$backup_file" 2>/dev/null; then
        print_status "Backup created: $backup_file"
        log_event "BACKUP: $file_path -> $backup_file"
    else
        print_error "Failed to create backup for: $file_path"
        log_event "BACKUP_FAILED: $file_path"
    fi
}

# Function to start monitoring
start_monitoring() {
    print_status "Starting file monitoring on: $WATCH_DIR"
    
    # Check if directory exists
    if [ ! -d "$WATCH_DIR" ]; then
        print_error "Directory does not exist: $WATCH_DIR"
        exit 1
    fi
    
    # Start inotifywait in background
    inotifywait -m -r -e modify,create,delete,move,attrib \
        --format '%e %w%f' \
        "$WATCH_DIR" | while read -r event_type file_path; do
        handle_file_event "$event_type" "$file_path"
    done &
    
    # Save PID
    echo $! > "$PID_FILE"
    
    print_status "File monitoring started (PID: $(cat "$PID_FILE"))"
    print_status "Log file: $LOG_FILE"
    print_status "Press Ctrl+C to stop monitoring"
    
    # Wait for the background process
    wait
}

# Function to stop monitoring
stop_monitoring() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            print_status "Stopping file monitor (PID: $pid)..."
            kill "$pid"
            rm -f "$PID_FILE"
            print_status "File monitor stopped"
        else
            print_warning "Process not running, removing stale PID file"
            rm -f "$PID_FILE"
        fi
    else
        print_warning "No PID file found"
    fi
}

# Function to show status
show_status() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            print_status "File monitor is running (PID: $pid)"
            print_status "Watching directory: $WATCH_DIR"
            print_status "Log file: $LOG_FILE"
        else
            print_warning "PID file exists but process is not running"
            rm -f "$PID_FILE"
        fi
    else
        print_status "File monitor is not running"
    fi
}

# Function to show recent events
show_recent_events() {
    if [ -f "$LOG_FILE" ]; then
        print_status "Recent file events:"
        tail -20 "$LOG_FILE" | while read -r line; do
            echo "  $line"
        done
    else
        print_warning "No log file found"
    fi
}

# Function to cleanup
cleanup() {
    print_status "Cleaning up..."
    stop_monitoring
    print_status "Cleanup completed"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS] [DIRECTORY]"
    echo ""
    echo "Options:"
    echo "  start [DIR]     Start monitoring (default: current directory)"
    echo "  stop            Stop monitoring"
    echo "  status          Show monitoring status"
    echo "  events          Show recent events"
    echo "  help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 start /home/user/documents"
    echo "  $0 stop"
    echo "  $0 status"
    echo "  $0 events"
}

# Main script logic
main() {
    local action="${1:-start}"
    local directory="${2:-.}"
    
    case "$action" in
        "start")
            check_dependencies
            setup_monitoring
            WATCH_DIR="$directory"
            start_monitoring
            ;;
        
        "stop")
            stop_monitoring
            ;;
        
        "status")
            show_status
            ;;
        
        "events")
            show_recent_events
            ;;
        
        "help"|"-h"|"--help")
            show_usage
            ;;
        
        *)
            print_error "Unknown action: $action"
            show_usage
            exit 1
            ;;
    esac
}

# Trap signals for cleanup
trap cleanup EXIT
trap 'print_status "Interrupted by user"; exit 0' INT TERM

# Run main function with all arguments
main "$@"
