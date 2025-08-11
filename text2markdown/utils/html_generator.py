"""
HTML generation utilities for markdown files
"""

import logging
import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from jinja2 import Template

from .config import OutputConfig


class HTMLGenerator:
    """Generate HTML files from markdown content"""
    
    def __init__(self, config: OutputConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, Template]:
        """Load HTML templates"""
        templates = {}
        
        # Default template
        default_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        
        .container {
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }
        
        h1, h2, h3, h4, h5, h6 {
            color: #2c3e50;
            margin-top: 30px;
            margin-bottom: 15px;
        }
        
        h1 { 
            border-bottom: 3px solid #3498db; 
            padding-bottom: 15px;
            font-size: 2.5em;
        }
        
        h2 { 
            border-bottom: 2px solid #ecf0f1; 
            padding-bottom: 10px;
            font-size: 2em;
        }
        
        h3 { font-size: 1.5em; }
        h4 { font-size: 1.3em; }
        h5 { font-size: 1.1em; }
        h6 { font-size: 1em; }
        
        p {
            margin-bottom: 15px;
            text-align: justify;
        }
        
        code {
            background-color: #f8f9fa;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', monospace;
            font-size: 0.9em;
            color: #e74c3c;
        }
        
        pre {
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            overflow-x: auto;
            border-left: 4px solid #3498db;
            margin: 20px 0;
        }
        
        pre code {
            background: none;
            padding: 0;
            color: #333;
        }
        
        blockquote {
            border-left: 4px solid #3498db;
            margin: 20px 0;
            padding: 10px 20px;
            background-color: #f8f9fa;
            color: #7f8c8d;
            font-style: italic;
        }
        
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        th, td {
            border: 1px solid #ddd;
            padding: 12px 15px;
            text-align: left;
        }
        
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }
        
        tr:nth-child(even) {
            background-color: #f8f9fa;
        }
        
        tr:hover {
            background-color: #e3f2fd;
        }
        
        a {
            color: #3498db;
            text-decoration: none;
            border-bottom: 1px solid transparent;
            transition: border-bottom 0.3s ease;
        }
        
        a:hover {
            border-bottom: 1px solid #3498db;
        }
        
        ul, ol {
            margin: 15px 0;
            padding-left: 30px;
        }
        
        li {
            margin: 8px 0;
        }
        
        .toc {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            margin: 20px 0;
            border: 1px solid #e9ecef;
        }
        
        .toc h2 {
            margin-top: 0;
            border-bottom: 2px solid #3498db;
        }
        
        .toc ul {
            list-style-type: none;
            padding-left: 0;
        }
        
        .toc li {
            margin: 8px 0;
            padding-left: 20px;
        }
        
        .toc a {
            color: #2c3e50;
            font-weight: 500;
        }
        
        .toc a:hover {
            color: #3498db;
        }
        
        .highlight {
            background-color: #fff3cd;
            padding: 2px 4px;
            border-radius: 3px;
        }
        
        .navigation {
            background: #2c3e50;
            color: white;
            padding: 15px 0;
            margin-bottom: 30px;
            border-radius: 6px;
        }
        
        .navigation a {
            color: white;
            margin-right: 20px;
            font-weight: 500;
        }
        
        .navigation a:hover {
            color: #3498db;
        }
        
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e9ecef;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
        }
        
        @media (max-width: 768px) {
            body {
                padding: 10px;
            }
            
            .container {
                padding: 20px;
            }
            
            h1 { font-size: 2em; }
            h2 { font-size: 1.5em; }
        }
    </style>
</head>
<body>
    <div class="navigation">
        <a href="index.html">Home</a>
        <a href="menu.html">Menu</a>
        <span style="float: right;">Generated by Text2Markdown</span>
    </div>
    
    <div class="container">
        {{ content }}
    </div>
    
    <div class="footer">
        <p>Generated by Text2Markdown - AI-powered text to markdown conversion</p>
        <p>Last updated: {{ timestamp }}</p>
    </div>
</body>
</html>
"""
        
        templates['default'] = Template(default_template)
        
        # Minimal template
        minimal_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        
        h1, h2, h3, h4, h5, h6 {
            color: #333;
        }
        
        code {
            background-color: #f4f4f4;
            padding: 2px 4px;
            border-radius: 3px;
        }
        
        pre {
            background-color: #f4f4f4;
            padding: 10px;
            border-radius: 3px;
            overflow-x: auto;
        }
        
        table {
            border-collapse: collapse;
            width: 100%;
        }
        
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        
        th {
            background-color: #f2f2f2;
        }
    </style>
</head>
<body>
    {{ content }}
</body>
</html>
"""
        
        templates['minimal'] = Template(minimal_template)
        
        return templates
    
    def generate_html_from_markdown(self, markdown_content: str, title: str = "", template_name: str = "default") -> str:
        """Generate HTML from markdown content"""
        try:
            import markdown
            from markdown.extensions import codehilite, toc, tables
            
            # Configure markdown extensions
            extensions = [
                'markdown.extensions.codehilite',
                'markdown.extensions.toc',
                'markdown.extensions.tables',
                'markdown.extensions.fenced_code',
                'markdown.extensions.nl2br',
                'markdown.extensions.smarty'
            ]
            
            # Convert markdown to HTML
            html_content = markdown.markdown(
                markdown_content,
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
            
        except ImportError:
            self.logger.warning("Markdown library not available, using basic HTML")
            html_content = self._basic_html_escape(markdown_content)
        
        # Get template
        template = self.templates.get(template_name, self.templates['default'])
        
        # Render template
        from datetime import datetime
        html = template.render(
            title=title or "Markdown Document",
            content=html_content,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        return html
    
    def _basic_html_escape(self, text: str) -> str:
        """Basic HTML escaping for fallback"""
        import html
        escaped_text = html.escape(text)
        lines = escaped_text.split('\n')
        html_lines = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                # Simple header detection
                level = len(stripped) - len(stripped.lstrip('#'))
                content = stripped.lstrip('#').strip()
                html_lines.append(f'<h{min(level, 6)}>{content}</h{min(level, 6)}>')
            elif stripped.startswith('- ') or stripped.startswith('* '):
                # Simple list detection
                content = stripped[2:]
                html_lines.append(f'<li>{content}</li>')
            elif stripped.startswith('1. '):
                # Simple numbered list detection
                content = stripped[3:]
                html_lines.append(f'<li>{content}</li>')
            else:
                html_lines.append(f'<p>{line}</p>')
        
        return ''.join(html_lines)
    
    def generate_html_file(self, markdown_file: str, output_file: str, template_name: str = "default") -> bool:
        """Generate HTML file from markdown file"""
        try:
            # Read markdown file
            with open(markdown_file, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Generate title from filename
            title = os.path.splitext(os.path.basename(markdown_file))[0]
            
            # Generate HTML
            html_content = self.generate_html_from_markdown(markdown_content, title, template_name)
            
            # Write HTML file
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"Generated HTML: {markdown_file} -> {output_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating HTML for {markdown_file}: {e}")
            return False
    
    def generate_index_html(self, markdown_files: List[str], output_dir: str) -> bool:
        """Generate index.html with links to all markdown files"""
        try:
            # Create index content
            index_content = """# Text2Markdown Wiki

Welcome to your AI-generated markdown wiki!

## Available Documents

"""
            
            for markdown_file in sorted(markdown_files):
                if markdown_file.endswith('.md'):
                    filename = os.path.basename(markdown_file)
                    name_without_ext = os.path.splitext(filename)[0]
                    html_filename = f"{name_without_ext}.html"
                    
                    index_content += f"- [{name_without_ext}]({html_filename})\n"
            
            index_content += """

---

*This wiki was automatically generated by Text2Markdown using AI-powered text conversion.*
"""
            
            # Generate HTML
            html_content = self.generate_html_from_markdown(index_content, "Text2Markdown Wiki")
            
            # Write index.html
            index_file = os.path.join(output_dir, "index.html")
            with open(index_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"Generated index.html: {index_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating index.html: {e}")
            return False
    
    def batch_generate_html(self, markdown_dir: str, html_dir: str, template_name: str = "default") -> List[str]:
        """Generate HTML files for all markdown files in a directory"""
        generated_files = []
        
        try:
            # Find all markdown files
            markdown_files = []
            for root, dirs, files in os.walk(markdown_dir):
                for file in files:
                    if file.endswith('.md'):
                        markdown_files.append(os.path.join(root, file))
            
            # Generate HTML for each file
            for markdown_file in markdown_files:
                # Calculate relative path
                rel_path = os.path.relpath(markdown_file, markdown_dir)
                name_without_ext = os.path.splitext(rel_path)[0]
                html_file = os.path.join(html_dir, f"{name_without_ext}.html")
                
                if self.generate_html_file(markdown_file, html_file, template_name):
                    generated_files.append(html_file)
            
            # Generate index.html
            if markdown_files:
                self.generate_index_html(markdown_files, html_dir)
            
            self.logger.info(f"Generated {len(generated_files)} HTML files")
            return generated_files
            
        except Exception as e:
            self.logger.error(f"Error in batch HTML generation: {e}")
            return generated_files
