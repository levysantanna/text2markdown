"""
Qt interface for KDE markdown viewer
"""

import logging
import os
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
        QTreeWidget, QTreeWidgetItem, QSplitter, QTextEdit, QLabel,
        QPushButton, QFileDialog, QMenuBar, QStatusBar, QProgressBar,
        QTabWidget, QWebEngineView, QWebEnginePage
    )
    from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QUrl
    from PyQt6.QtGui import QAction, QFont, QIcon, QPixmap
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    QT_AVAILABLE = True
except ImportError:
    QT_AVAILABLE = False
    logging.warning("PyQt6 not available, Qt interface disabled")

from ..utils.config import UIConfig


class MarkdownRenderer:
    """Markdown to HTML renderer"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def render_markdown(self, markdown_text: str, title: str = "") -> str:
        """Convert markdown to HTML"""
        try:
            import markdown
            from markdown.extensions import codehilite, toc, tables
            
            # Configure markdown extensions
            extensions = [
                'markdown.extensions.codehilite',
                'markdown.extensions.toc',
                'markdown.extensions.tables',
                'markdown.extensions.fenced_code',
                'markdown.extensions.nl2br'
            ]
            
            # Convert markdown to HTML
            html = markdown.markdown(
                markdown_text,
                extensions=extensions,
                extension_configs={
                    'codehilite': {
                        'css_class': 'highlight',
                        'use_pygments': True
                    },
                    'toc': {
                        'title': 'Table of Contents',
                        'permalink': True
                    }
                }
            )
            
            # Wrap in HTML document
            full_html = self._create_html_document(html, title)
            return full_html
            
        except ImportError:
            self.logger.warning("Markdown library not available, using basic HTML")
            return self._basic_html_escape(markdown_text, title)
        except Exception as e:
            self.logger.error(f"Error rendering markdown: {e}")
            return self._basic_html_escape(markdown_text, title)
    
    def _create_html_document(self, content: str, title: str) -> str:
        """Create complete HTML document with styling"""
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title or 'Markdown Document'}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #fafafa;
        }}
        
        .markdown-body {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            color: #2c3e50;
            margin-top: 30px;
            margin-bottom: 15px;
        }}
        
        h1 {{ border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ border-bottom: 1px solid #ecf0f1; padding-bottom: 8px; }}
        
        code {{
            background-color: #f8f9fa;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 0.9em;
        }}
        
        pre {{
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            border-left: 4px solid #3498db;
        }}
        
        pre code {{
            background: none;
            padding: 0;
        }}
        
        blockquote {{
            border-left: 4px solid #3498db;
            margin: 0;
            padding-left: 20px;
            color: #7f8c8d;
        }}
        
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        
        th, td {{
            border: 1px solid #ddd;
            padding: 8px 12px;
            text-align: left;
        }}
        
        th {{
            background-color: #f8f9fa;
            font-weight: bold;
        }}
        
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        .toc {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        
        .toc ul {{
            list-style-type: none;
            padding-left: 0;
        }}
        
        .toc li {{
            margin: 5px 0;
        }}
        
        .toc a {{
            color: #2c3e50;
        }}
    </style>
</head>
<body>
    <div class="markdown-body">
        {content}
    </div>
</body>
</html>
"""
    
    def _basic_html_escape(self, text: str, title: str) -> str:
        """Basic HTML escaping for fallback"""
        import html
        escaped_text = html.escape(text)
        lines = escaped_text.split('\n')
        html_lines = []
        
        for line in lines:
            if line.strip().startswith('#'):
                # Simple header detection
                level = len(line) - len(line.lstrip('#'))
                content = line.lstrip('#').strip()
                html_lines.append(f'<h{min(level, 6)}>{content}</h{min(level, 6)}>')
            else:
                html_lines.append(f'<p>{line}</p>')
        
        return self._create_html_document(''.join(html_lines), title)


class FileTreeWidget(QTreeWidget):
    """File tree widget for browsing markdown files"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.setHeaderLabel("Markdown Files")
        self.setColumnCount(1)
        self.itemClicked.connect(self._on_item_clicked)
        self.files = {}
    
    def load_directory(self, directory: str):
        """Load markdown files from directory"""
        self.clear()
        self.files.clear()
        
        if not os.path.exists(directory):
            self.logger.warning(f"Directory does not exist: {directory}")
            return
        
        try:
            for root, dirs, files in os.walk(directory):
                # Skip hidden directories
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                
                for file in files:
                    if file.endswith('.md'):
                        file_path = os.path.join(root, file)
                        relative_path = os.path.relpath(file_path, directory)
                        
                        # Create tree structure
                        parts = relative_path.split(os.sep)
                        current_level = self.invisibleRootItem()
                        
                        for i, part in enumerate(parts[:-1]):
                            # Find or create directory item
                            found = False
                            for j in range(current_level.childCount()):
                                child = current_level.child(j)
                                if child.text(0) == part:
                                    current_level = child
                                    found = True
                                    break
                            
                            if not found:
                                dir_item = QTreeWidgetItem(current_level)
                                dir_item.setText(0, part)
                                dir_item.setIcon(0, self._get_folder_icon())
                                current_level = dir_item
                        
                        # Add file item
                        file_item = QTreeWidgetItem(current_level)
                        file_item.setText(0, parts[-1])
                        file_item.setIcon(0, self._get_file_icon())
                        self.files[file_item] = file_path
            
            self.expandAll()
            
        except Exception as e:
            self.logger.error(f"Error loading directory {directory}: {e}")
    
    def _on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """Handle item click"""
        if item in self.files:
            file_path = self.files[item]
            self.parent().load_markdown_file(file_path)
    
    def _get_folder_icon(self):
        """Get folder icon"""
        # Return a simple text icon for now
        return QIcon()
    
    def _get_file_icon(self):
        """Get file icon"""
        # Return a simple text icon for now
        return QIcon()


class MarkdownViewer(QMainWindow):
    """Main markdown viewer window"""
    
    def __init__(self, config: UIConfig, markdown_dir: str = ""):
        super().__init__()
        
        if not QT_AVAILABLE:
            raise ImportError("PyQt6 is required for the Qt interface")
        
        self.config = config
        self.markdown_dir = markdown_dir
        self.logger = logging.getLogger(__name__)
        self.renderer = MarkdownRenderer()
        self.current_file = None
        
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()
        
        if markdown_dir:
            self.load_markdown_directory(markdown_dir)
    
    def setup_ui(self):
        """Setup the user interface"""
        self.setWindowTitle("Text2Markdown Viewer")
        self.setGeometry(100, 100, self.config.window_width, self.config.window_height)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Create splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # Create file tree
        self.file_tree = FileTreeWidget(self)
        self.file_tree.setMaximumWidth(300)
        splitter.addWidget(self.file_tree)
        
        # Create tab widget for multiple documents
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        splitter.addWidget(self.tab_widget)
        
        # Set splitter proportions
        splitter.setSizes([200, 800])
        
        # Apply theme
        self.apply_theme()
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('&File')
        
        open_action = QAction('&Open Directory', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.open_directory)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('E&xit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu('&View')
        
        refresh_action = QAction('&Refresh', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.refresh_view)
        view_menu.addAction(refresh_action)
        
        # Help menu
        help_menu = menubar.addMenu('&Help')
        
        about_action = QAction('&About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_status_bar(self):
        """Setup status bar"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Add progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        # Add status label
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)
    
    def apply_theme(self):
        """Apply theme styling"""
        if self.config.theme == "dark":
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #2b2b2b;
                    color: #ffffff;
                }
                QTreeWidget {
                    background-color: #3c3c3c;
                    color: #ffffff;
                    border: 1px solid #555555;
                }
                QTabWidget::pane {
                    border: 1px solid #555555;
                    background-color: #2b2b2b;
                }
                QTabBar::tab {
                    background-color: #3c3c3c;
                    color: #ffffff;
                    padding: 8px 16px;
                }
                QTabBar::tab:selected {
                    background-color: #4a4a4a;
                }
            """)
        else:
            self.setStyleSheet("")
    
    def open_directory(self):
        """Open directory dialog"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Markdown Directory",
            self.markdown_dir or os.getcwd()
        )
        
        if directory:
            self.load_markdown_directory(directory)
    
    def load_markdown_directory(self, directory: str):
        """Load markdown files from directory"""
        self.markdown_dir = directory
        self.file_tree.load_directory(directory)
        self.status_label.setText(f"Loaded directory: {directory}")
    
    def load_markdown_file(self, file_path: str):
        """Load and display a markdown file"""
        try:
            # Check if file is already open
            for i in range(self.tab_widget.count()):
                if self.tab_widget.tabData(i) == file_path:
                    self.tab_widget.setCurrentIndex(i)
                    return
            
            # Read markdown file
            with open(file_path, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Render to HTML
            title = os.path.basename(file_path)
            html_content = self.renderer.render_markdown(markdown_content, title)
            
            # Create web view
            web_view = QWebEngineView()
            web_view.setHtml(html_content, QUrl.fromLocalFile(file_path))
            
            # Add to tab widget
            tab_index = self.tab_widget.addTab(web_view, title)
            self.tab_widget.setTabData(tab_index, file_path)
            self.tab_widget.setCurrentIndex(tab_index)
            
            self.current_file = file_path
            self.status_label.setText(f"Loaded: {title}")
            
        except Exception as e:
            self.logger.error(f"Error loading markdown file {file_path}: {e}")
            self.status_label.setText(f"Error loading file: {e}")
    
    def close_tab(self, index: int):
        """Close a tab"""
        self.tab_widget.removeTab(index)
    
    def refresh_view(self):
        """Refresh the current view"""
        if self.markdown_dir:
            self.load_markdown_directory(self.markdown_dir)
    
    def show_about(self):
        """Show about dialog"""
        from PyQt6.QtWidgets import QMessageBox
        
        QMessageBox.about(
            self,
            "About Text2Markdown Viewer",
            "Text2Markdown Viewer\n\n"
            "A Qt-based markdown viewer for KDE\n"
            "Part of the Text2Markdown project\n\n"
            "Version 1.0.0"
        )
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.logger.info("Closing markdown viewer")
        event.accept()


def create_markdown_viewer(config: UIConfig, markdown_dir: str = "") -> Optional[MarkdownViewer]:
    """Create and return a markdown viewer instance"""
    if not QT_AVAILABLE:
        logging.error("PyQt6 is not available. Cannot create Qt interface.")
        return None
    
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        viewer = MarkdownViewer(config, markdown_dir)
        return viewer
        
    except Exception as e:
        logging.error(f"Failed to create markdown viewer: {e}")
        return None


def run_markdown_viewer(config: UIConfig, markdown_dir: str = ""):
    """Run the markdown viewer application"""
    if not QT_AVAILABLE:
        logging.error("PyQt6 is not available. Cannot run Qt interface.")
        return
    
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        viewer = MarkdownViewer(config, markdown_dir)
        viewer.show()
        
        sys.exit(app.exec())
        
    except Exception as e:
        logging.error(f"Failed to run markdown viewer: {e}")
