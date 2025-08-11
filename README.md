# Text2Markdown

🤖 **AI-powered text to markdown conversion with real-time synchronization**

A comprehensive system that monitors directories full of text files and converts them to markdown format using lightweight AI models. Features real-time synchronization, Qt desktop interface, and web browser support.

## ✨ Features

- **🤖 AI Enhancement**: Uses lightweight transformer models to improve text formatting and structure
- **🔄 Real-time Sync**: Monitors file changes using Linux inotify and updates automatically
- **📱 Qt Interface**: Native KDE application for browsing markdown files
- **🌐 Web Support**: Generates beautiful HTML files for web browser viewing
- **📋 Navigation Menus**: Automatic menu generation for easy browsing
- **⚡ Lightweight**: Fast processing with minimal resource usage
- **🔧 Configurable**: Extensive configuration options for customization

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/text2markdown.git
cd text2markdown

# Install dependencies
pip install -r requirements.txt

# Install system dependencies (Linux)
sudo apt-get install inotify-tools  # Ubuntu/Debian
# or
sudo yum install inotify-tools      # RHEL/CentOS
```

### Basic Usage

```bash
# Convert a directory of text files
python text2markdown_cli.py /path/to/text/files

# Start with Qt interface
python text2markdown_cli.py /path/to/text/files --qt

# Use custom configuration
python text2markdown_cli.py /path/to/text/files --config config.yaml
```

### Example

```bash
# Test with sample files
python text2markdown_cli.py examples/sample_texts --qt
```

## 📁 Directory Structure

After running the application:

```
your_project/
├── text_files/          # Original text files
├── markdown/            # Generated markdown files
│   ├── index.md        # Navigation menu
│   ├── file1.md
│   └── file2.md
└── html/               # HTML files (optional)
    ├── index.html      # Web navigation
    ├── file1.html
    └── file2.html
```

## 🏗️ Architecture

```
text2markdown/
├── core/
│   ├── converter.py      # AI-powered text conversion
│   └── file_monitor.py   # Real-time file monitoring
├── utils/
│   ├── config.py         # Configuration management
│   ├── html_generator.py # HTML generation
│   └── menu_generator.py # Navigation menu creation
├── ui/
│   └── qt_interface.py   # Qt desktop interface
└── main.py              # Main application
```

## 🔧 Configuration

Create a `config.yaml` file to customize behavior:

```yaml
# AI Model Configuration
ai:
  model_name: "microsoft/DialoGPT-small"
  max_length: 512
  temperature: 0.7
  use_gpu: false

# File Monitoring
file_monitor:
  file_patterns: ["*.txt"]
  ignore_patterns: ["*.tmp", "*.bak"]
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

## 🎯 Use Cases

- **Documentation Management**: Convert plain text documentation to structured markdown
- **Note Taking**: Transform text notes into beautiful, searchable documents
- **Content Creation**: Enhance writing with AI-powered formatting
- **Knowledge Base**: Create wiki-like systems from text files
- **Academic Writing**: Improve structure and formatting of academic documents

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_system.py
```

## 📚 Documentation

- **[Complete Documentation](docs/README.md)**: Comprehensive guide with examples
- **[Configuration Guide](docs/configuration.md)**: Detailed configuration options
- **[API Reference](docs/api.md)**: Developer documentation
- **[Troubleshooting](docs/troubleshooting.md)**: Common issues and solutions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Hugging Face](https://huggingface.co/) for AI models
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) for desktop interface
- [Watchdog](https://python-watchdog.readthedocs.io/) for file monitoring
- [Markdown](https://python-markdown.github.io/) for HTML generation

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/text2markdown/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/text2markdown/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/text2markdown/wiki)

---

**Made with ❤️ for the open source community**
