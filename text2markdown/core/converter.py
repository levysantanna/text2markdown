"""
AI-powered text to markdown converter
"""

import logging
import re
import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available, using fallback conversion")

from ..utils.config import AIConfig


@dataclass
class ConversionResult:
    """Result of text to markdown conversion"""
    original_text: str
    markdown_text: str
    metadata: Dict[str, Any]
    processing_time: float
    ai_enhanced: bool


class TextToMarkdownConverter:
    """
    AI-powered text to markdown converter using a lightweight model
    """
    
    def __init__(self, config: AIConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if config.use_gpu and torch.cuda.is_available() else "cpu"
        
        if TRANSFORMERS_AVAILABLE:
            self._load_model()
        else:
            self.logger.warning("Using fallback conversion without AI enhancement")
    
    def _load_model(self):
        """Load the AI model and tokenizer"""
        try:
            self.logger.info(f"Loading model: {self.config.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            
            if self.device == "cuda":
                self.model = self.model.to(self.device)
            
            # Set pad token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.logger.info(f"Model loaded successfully on {self.device}")
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            self.model = None
            self.tokenizer = None
    
    def convert_text(self, text: str, filename: str = "") -> ConversionResult:
        """
        Convert plain text to markdown with AI enhancement
        
        Args:
            text: Input plain text
            filename: Original filename for context
            
        Returns:
            ConversionResult with markdown text and metadata
        """
        import time
        start_time = time.time()
        
        # Basic markdown conversion
        markdown_text = self._basic_conversion(text)
        
        # AI enhancement if available
        ai_enhanced = False
        if self.model and self.tokenizer:
            try:
                enhanced_markdown = self._ai_enhance(markdown_text, filename)
                if enhanced_markdown:
                    markdown_text = enhanced_markdown
                    ai_enhanced = True
            except Exception as e:
                self.logger.error(f"AI enhancement failed: {e}")
        
        processing_time = time.time() - start_time
        
        metadata = {
            "filename": filename,
            "original_length": len(text),
            "markdown_length": len(markdown_text),
            "ai_enhanced": ai_enhanced,
            "model_used": self.config.model_name if ai_enhanced else None
        }
        
        return ConversionResult(
            original_text=text,
            markdown_text=markdown_text,
            metadata=metadata,
            processing_time=processing_time,
            ai_enhanced=ai_enhanced
        )
    
    def _basic_conversion(self, text: str) -> str:
        """
        Basic text to markdown conversion without AI
        """
        lines = text.split('\n')
        markdown_lines = []
        in_list = False
        in_code_block = False
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Skip empty lines
            if not stripped:
                markdown_lines.append('')
                continue
            
            # Detect code blocks
            if stripped.startswith('```') or stripped.startswith('`'):
                in_code_block = not in_code_block
                markdown_lines.append(line)
                continue
            
            if in_code_block:
                markdown_lines.append(line)
                continue
            
            # Headers
            if stripped.startswith('#'):
                markdown_lines.append(line)
                continue
            
            # Lists
            if re.match(r'^[\-\*\+]\s+', stripped):
                if not in_list:
                    markdown_lines.append('')
                in_list = True
                markdown_lines.append(line)
                continue
            elif re.match(r'^\d+\.\s+', stripped):
                if not in_list:
                    markdown_lines.append('')
                in_list = True
                markdown_lines.append(line)
                continue
            else:
                in_list = False
            
            # Bold and italic
            line = re.sub(r'\*\*(.*?)\*\*', r'**\1**', line)
            line = re.sub(r'\*(.*?)\*', r'*\1*', line)
            
            # Links
            line = re.sub(r'https?://[^\s]+', r'<\1>', line)
            
            # Code inline
            line = re.sub(r'`([^`]+)`', r'`\1`', line)
            
            markdown_lines.append(line)
        
        return '\n'.join(markdown_lines)
    
    def _ai_enhance(self, markdown_text: str, filename: str) -> Optional[str]:
        """
        Enhance markdown using AI model
        """
        if not self.model or not self.tokenizer:
            return None
        
        try:
            # Create prompt for enhancement
            prompt = self._create_enhancement_prompt(markdown_text, filename)
            
            # Tokenize input
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                max_length=self.config.max_length,
                truncation=True,
                padding=True
            )
            
            if self.device == "cuda":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate enhanced text
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=self.config.max_length,
                    temperature=self.config.temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    num_return_sequences=1
                )
            
            # Decode output
            enhanced_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract the enhanced markdown part
            enhanced_markdown = self._extract_enhanced_markdown(enhanced_text, prompt)
            
            return enhanced_markdown if enhanced_markdown else markdown_text
            
        except Exception as e:
            self.logger.error(f"AI enhancement error: {e}")
            return None
    
    def _create_enhancement_prompt(self, markdown_text: str, filename: str) -> str:
        """
        Create a prompt for AI enhancement
        """
        context = f"File: {filename}\n" if filename else ""
        
        prompt = f"""{context}Enhance this markdown text with better formatting, structure, and clarity:

{markdown_text}

Enhanced markdown:
"""
        return prompt
    
    def _extract_enhanced_markdown(self, full_text: str, prompt: str) -> Optional[str]:
        """
        Extract the enhanced markdown from the AI response
        """
        # Find the part after the prompt
        if prompt in full_text:
            enhanced_part = full_text.split(prompt, 1)[1]
            return enhanced_part.strip()
        
        return None
    
    def convert_file(self, input_path: str, output_path: str) -> ConversionResult:
        """
        Convert a text file to markdown file
        
        Args:
            input_path: Path to input text file
            output_path: Path to output markdown file
            
        Returns:
            ConversionResult
        """
        try:
            # Read input file
            with open(input_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # Convert text
            result = self.convert_text(text, os.path.basename(input_path))
            
            # Write output file
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result.markdown_text)
            
            self.logger.info(f"Converted {input_path} -> {output_path}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error converting file {input_path}: {e}")
            raise
    
    def batch_convert(self, input_files: List[str], output_dir: str) -> List[ConversionResult]:
        """
        Convert multiple text files to markdown
        
        Args:
            input_files: List of input file paths
            output_dir: Output directory for markdown files
            
        Returns:
            List of ConversionResult
        """
        results = []
        
        for input_file in input_files:
            try:
                filename = os.path.basename(input_file)
                name_without_ext = os.path.splitext(filename)[0]
                output_file = os.path.join(output_dir, f"{name_without_ext}.md")
                
                result = self.convert_file(input_file, output_file)
                results.append(result)
                
            except Exception as e:
                self.logger.error(f"Error in batch conversion for {input_file}: {e}")
                continue
        
        return results
