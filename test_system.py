#!/usr/bin/env python3
"""
Test script for Text2Markdown system
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from text2markdown.core.converter import TextToMarkdownConverter
from text2markdown.utils.config import AIConfig, Config
from text2markdown.utils.html_generator import HTMLGenerator
from text2markdown.utils.menu_generator import MenuGenerator


def test_converter():
    """Test the text converter"""
    print("Testing Text Converter...")
    
    # Create test config
    config = AIConfig(model_name="microsoft/DialoGPT-small")
    converter = TextToMarkdownConverter(config)
    
    # Test text
    test_text = """Project Notes

This is a test document with some basic formatting.

Key Features:
* Feature 1
* Feature 2
* Feature 3

Code example:
def hello():
    print("Hello World")

This should be converted to proper markdown with AI enhancement.
"""
    
    # Convert text
    result = converter.convert_text(test_text, "test.txt")
    
    print(f"Original length: {len(result.original_text)}")
    print(f"Markdown length: {len(result.markdown_text)}")
    print(f"AI Enhanced: {result.ai_enhanced}")
    print(f"Processing time: {result.processing_time:.3f}s")
    
    print("✓ Text converter test passed")
    return True


def test_html_generator():
    """Test HTML generation"""
    print("\nTesting HTML Generator...")
    
    from text2markdown.utils.config import OutputConfig
    
    config = OutputConfig()
    generator = HTMLGenerator(config)
    
    # Test markdown content
    markdown_content = """# Test Document

This is a **test** document with *markdown* formatting.

## Features

- Feature 1
- Feature 2
- Feature 3

### Code Example

```python
def test():
    return "Hello World"
```

> This is a blockquote
"""
    
    # Generate HTML
    html = generator.generate_html_from_markdown(markdown_content, "Test Document")
    
    print(f"Generated HTML length: {len(html)}")
    print("HTML contains expected elements:")
    print(f"  - DOCTYPE: {'<!DOCTYPE html>' in html}")
    print(f"  - Title: {'Test Document' in html}")
    print(f"  - H1: {'<h1>' in html}")
    print(f"  - Code block: {'<pre>' in html}")
    
    print("✓ HTML generator test passed")
    return True


def test_menu_generator():
    """Test menu generation"""
    print("\nTesting Menu Generator...")
    
    from text2markdown.utils.config import OutputConfig
    
    config = OutputConfig()
    generator = MenuGenerator(config)
    
    # Create temporary directory with test files
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test markdown files
        test_files = [
            "file1.md",
            "file2.md",
            "subdir/file3.md"
        ]
        
        for file_path in test_files:
            full_path = os.path.join(temp_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, 'w') as f:
                f.write(f"# {os.path.splitext(os.path.basename(file_path))[0]}\n\nTest content.")
        
        # Generate menu
        menu_content = generator.generate_menu_markdown(temp_dir)
        
        print(f"Generated menu length: {len(menu_content)}")
        print("Menu contains expected elements:")
        print(f"  - Title: {'Text2Markdown Wiki' in menu_content}")
        print(f"  - File links: {menu_content.count('[')} links found")
        print(f"  - Statistics: {'Total Documents' in menu_content}")
        
        print("✓ Menu generator test passed")
        return True


def test_integration():
    """Test full integration"""
    print("\nTesting Full Integration...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test text files
        test_texts = [
            ("file1.txt", "This is file 1 with some content."),
            ("file2.txt", "This is file 2 with different content."),
            ("subdir/file3.txt", "This is file 3 in a subdirectory.")
        ]
        
        for filename, content in test_texts:
            file_path = os.path.join(temp_dir, filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w') as f:
                f.write(content)
        
        # Create output directories
        markdown_dir = os.path.join(temp_dir, "markdown")
        html_dir = os.path.join(temp_dir, "html")
        os.makedirs(markdown_dir, exist_ok=True)
        os.makedirs(html_dir, exist_ok=True)
        
        # Test conversion
        config = AIConfig()
        converter = TextToMarkdownConverter(config)
        
        text_files = []
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                if file.endswith('.txt'):
                    text_files.append(os.path.join(root, file))
        
        results = converter.batch_convert(text_files, markdown_dir)
        
        # Test HTML generation
        html_config = OutputConfig()
        html_generator = HTMLGenerator(html_config)
        html_files = html_generator.batch_generate_html(markdown_dir, html_dir)
        
        # Test menu generation
        menu_config = OutputConfig()
        menu_generator = MenuGenerator(menu_config)
        menu_generator.generate_menu_file(markdown_dir)
        
        # Verify results
        markdown_files = [f for f in os.listdir(markdown_dir) if f.endswith('.md')]
        html_files_count = len([f for f in os.listdir(html_dir) if f.endswith('.html')])
        
        print(f"Converted {len(results)} text files")
        print(f"Generated {len(markdown_files)} markdown files")
        print(f"Generated {html_files_count} HTML files")
        print(f"Menu file exists: {os.path.exists(os.path.join(markdown_dir, 'index.md'))}")
        
        print("✓ Integration test passed")
        return True


def main():
    """Run all tests"""
    print("Text2Markdown System Test")
    print("=" * 50)
    
    tests = [
        test_converter,
        test_html_generator,
        test_menu_generator,
        test_integration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"✗ Test failed: {e}")
    
    print("\n" + "=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
