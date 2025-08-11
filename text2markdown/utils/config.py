"""
Configuration management for Text2Markdown
"""

import os
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any


@dataclass
class AIConfig:
    """AI model configuration"""
    model_name: str = "microsoft/DialoGPT-small"
    max_length: int = 512
    temperature: float = 0.7
    use_gpu: bool = False
    batch_size: int = 1


@dataclass
class FileMonitorConfig:
    """File monitoring configuration"""
    watch_paths: List[str] = field(default_factory=list)
    file_patterns: List[str] = field(default_factory=lambda: ["*.txt"])
    ignore_patterns: List[str] = field(default_factory=lambda: [
        "*.tmp", "*.swp", "*.bak", "__pycache__/*", ".git/*"
    ])
    debounce_delay: float = 1.0
    recursive: bool = True
    max_depth: int = 10


@dataclass
class OutputConfig:
    """Output configuration"""
    markdown_dir: str = "markdown"
    html_dir: str = "html"
    create_html: bool = True
    create_menu: bool = True
    menu_filename: str = "index.md"
    html_template: str = "default"


@dataclass
class UIConfig:
    """User interface configuration"""
    theme: str = "light"
    font_size: int = 12
    window_width: int = 1200
    window_height: int = 800
    auto_refresh: bool = True
    refresh_interval: int = 5


@dataclass
class Config:
    """Main configuration class"""
    ai: AIConfig = field(default_factory=AIConfig)
    file_monitor: FileMonitorConfig = field(default_factory=FileMonitorConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    log_level: str = "INFO"
    log_file: str = "text2markdown.log"

    @classmethod
    def from_file(cls, config_path: str) -> "Config":
        """Load configuration from YAML file"""
        if not os.path.exists(config_path):
            return cls()
        
        with open(config_path, 'r') as f:
            data = yaml.safe_load(f)
        
        return cls.from_dict(data)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create config from dictionary"""
        config = cls()
        
        if 'ai' in data:
            ai_data = data['ai']
            config.ai = AIConfig(
                model_name=ai_data.get('model_name', config.ai.model_name),
                max_length=ai_data.get('max_length', config.ai.max_length),
                temperature=ai_data.get('temperature', config.ai.temperature),
                use_gpu=ai_data.get('use_gpu', config.ai.use_gpu),
                batch_size=ai_data.get('batch_size', config.ai.batch_size)
            )
        
        if 'file_monitor' in data:
            fm_data = data['file_monitor']
            config.file_monitor = FileMonitorConfig(
                watch_paths=fm_data.get('watch_paths', config.file_monitor.watch_paths),
                file_patterns=fm_data.get('file_patterns', config.file_monitor.file_patterns),
                ignore_patterns=fm_data.get('ignore_patterns', config.file_monitor.ignore_patterns),
                debounce_delay=fm_data.get('debounce_delay', config.file_monitor.debounce_delay),
                recursive=fm_data.get('recursive', config.file_monitor.recursive),
                max_depth=fm_data.get('max_depth', config.file_monitor.max_depth)
            )
        
        if 'output' in data:
            out_data = data['output']
            config.output = OutputConfig(
                markdown_dir=out_data.get('markdown_dir', config.output.markdown_dir),
                html_dir=out_data.get('html_dir', config.output.html_dir),
                create_html=out_data.get('create_html', config.output.create_html),
                create_menu=out_data.get('create_menu', config.output.create_menu),
                menu_filename=out_data.get('menu_filename', config.output.menu_filename),
                html_template=out_data.get('html_template', config.output.html_template)
            )
        
        if 'ui' in data:
            ui_data = data['ui']
            config.ui = UIConfig(
                theme=ui_data.get('theme', config.ui.theme),
                font_size=ui_data.get('font_size', config.ui.font_size),
                window_width=ui_data.get('window_width', config.ui.window_width),
                window_height=ui_data.get('window_height', config.ui.window_height),
                auto_refresh=ui_data.get('auto_refresh', config.ui.auto_refresh),
                refresh_interval=ui_data.get('refresh_interval', config.ui.refresh_interval)
            )
        
        config.log_level = data.get('log_level', config.log_level)
        config.log_file = data.get('log_file', config.log_file)
        
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            'ai': {
                'model_name': self.ai.model_name,
                'max_length': self.ai.max_length,
                'temperature': self.ai.temperature,
                'use_gpu': self.ai.use_gpu,
                'batch_size': self.ai.batch_size
            },
            'file_monitor': {
                'watch_paths': self.file_monitor.watch_paths,
                'file_patterns': self.file_monitor.file_patterns,
                'ignore_patterns': self.file_monitor.ignore_patterns,
                'debounce_delay': self.file_monitor.debounce_delay,
                'recursive': self.file_monitor.recursive,
                'max_depth': self.file_monitor.max_depth
            },
            'output': {
                'markdown_dir': self.output.markdown_dir,
                'html_dir': self.output.html_dir,
                'create_html': self.output.create_html,
                'create_menu': self.output.create_menu,
                'menu_filename': self.output.menu_filename,
                'html_template': self.output.html_template
            },
            'ui': {
                'theme': self.ui.theme,
                'font_size': self.ui.font_size,
                'window_width': self.ui.window_width,
                'window_height': self.ui.window_height,
                'auto_refresh': self.ui.auto_refresh,
                'refresh_interval': self.ui.refresh_interval
            },
            'log_level': self.log_level,
            'log_file': self.log_file
        }
    
    def save(self, config_path: str):
        """Save configuration to YAML file"""
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, indent=2)
