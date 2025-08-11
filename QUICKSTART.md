# Quick Start Guide - Text2Markdown

Get up and running with Text2Markdown in 5 minutes!

## 🚀 Prerequisites

- **Python 3.8+** installed on your system
- **Linux system** (for inotify support)
- **Internet connection** (for downloading AI models)

## 📦 Installation

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/text2markdown.git
cd text2markdown

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Install System Dependencies

```bash
# Ubuntu/Debian
sudo apt-get install inotify-tools

# Fedora/RHEL
sudo yum install inotify-tools

# Arch Linux
sudo pacman -S inotify-tools
```

### Step 3: Make CLI Executable

```bash
chmod +x text2markdown_cli.py
```

## 🎯 First Run

### Step 1: Test with Sample Files

```bash
# Run the system with sample files
python text2markdown_cli.py examples/sample_texts --qt
```

This will:
- Convert the sample text files to markdown
- Generate HTML files
- Create a navigation menu
- Open the Qt interface to browse the results

### Step 2: Check the Results

After running, you'll find:

```
examples/
├── sample_texts/        # Original text files
├── markdown/            # Generated markdown files
│   ├── index.md        # Navigation menu
│   ├── README.md
│   ├── project_notes.md
│   └── ...
└── html/               # HTML files
    ├── index.html      # Web navigation
    ├── README.html
    └── ...
```

### Step 3: Browse Your Wiki

- **Qt Interface**: Browse markdown files in the desktop application
- **Web Browser**: Open `examples/html/index.html` in your browser
- **File System**: View markdown files directly in `examples/markdown/`

## 🔧 Basic Configuration

Create a `config.yaml` file in your project directory:

```yaml
# AI Model Configuration
ai:
  model_name: "microsoft/DialoGPT-small"
  use_gpu: false  # Set to true if you have a GPU

# File Monitoring
file_monitor:
  file_patterns: ["*.txt"]
  debounce_delay: 1.0

# Output Configuration
output:
  markdown_dir: "markdown"
  html_dir: "html"
  create_html: true
  create_menu: true

# UI Configuration
ui:
  theme: "light"
  window_width: 1200
  window_height: 800
```

## 📁 Using Your Own Files

### Step 1: Prepare Your Text Files

Create a directory with your `.txt` files:

```bash
mkdir my_documents
# Add your .txt files to this directory
```

### Step 2: Run the Converter

```bash
# Basic conversion
python text2markdown_cli.py my_documents

# With Qt interface
python text2markdown_cli.py my_documents --qt

# With custom output directory
python text2markdown_cli.py my_documents --output-dir /path/to/output
```

### Step 3: Monitor for Changes

The system will automatically:
- Convert existing files immediately
- Watch for new or modified files
- Update markdown and HTML files in real-time
- Regenerate navigation menus

## 🎨 Customization Options

### Different AI Models

```bash
# Use a different AI model
python text2markdown_cli.py my_documents --model "gpt2"

# Disable AI enhancement (basic conversion only)
python text2markdown_cli.py my_documents --model "none"
```

### Output Options

```bash
# Disable HTML generation
python text2markdown_cli.py my_documents --no-html

# Disable menu generation
python text2markdown_cli.py my_documents --no-menu

# Watch only (don't convert existing files)
python text2markdown_cli.py my_documents --watch-only
```

### Configuration File

```bash
# Use custom configuration
python text2markdown_cli.py my_documents --config my_config.yaml
```

## 🔍 Troubleshooting

### Common Issues

**"inotify-tools not found"**
```bash
# Install inotify-tools
sudo apt-get install inotify-tools  # Ubuntu/Debian
```

**"AI model loading failed"**
```bash
# Check internet connection
# Try different model
python text2markdown_cli.py my_documents --model "gpt2"
```

**"Qt interface not starting"**
```bash
# Install Qt dependencies
sudo apt-get install python3-pyqt6 python3-pyqt6-webengine

# Or use web interface only
python text2markdown_cli.py my_documents --no-qt
```

### Enable Debug Logging

Add to your `config.yaml`:

```yaml
log_level: "DEBUG"
log_file: "text2markdown.log"
```

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_system.py
```

## 📚 Next Steps

- **Read the [Complete Documentation](docs/README.md)** for detailed information
- **Check [Configuration Options](docs/configuration.md)** for advanced settings
- **Explore [API Reference](docs/api.md)** for developers
- **Join [Discussions](https://github.com/yourusername/text2markdown/discussions)** for community support

## 🆘 Getting Help

- **Issues**: [GitHub Issues](https://github.com/yourusername/text2markdown/issues)
- **Documentation**: [Wiki](https://github.com/yourusername/text2markdown/wiki)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/text2markdown/discussions)

---

**Happy converting! 🎉**
