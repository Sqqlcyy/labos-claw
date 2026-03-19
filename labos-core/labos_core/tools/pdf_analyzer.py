"""
PDF Analyzer tool for extracting structured content from papers.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ExtractedContent:
    """Content extracted from a PDF."""
    full_text: str = ""
    title: str = ""
    abstract: str = ""
    sections: dict[str, str] = field(default_factory=dict)
    formulas: list[str] = field(default_factory=list)
    figures: list[str] = field(default_factory=list)
    tables: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)
    page_count: int = 0


class PDFAnalyzerTool:
    """Tool for analyzing PDF papers."""

    def extract_from_file(self, file_path: str) -> ExtractedContent:
        """Extract content from a local PDF file."""
        content = ExtractedContent()

        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                content.page_count = len(pdf.pages)
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    content.full_text += text + "\n"

                    # Extract tables
                    tables = page.extract_tables()
                    if tables:
                        content.tables.extend([str(t)[:200] for t in tables[:2]])
        except ImportError:
            content.full_text = "pdfplumber not installed. Run: pip install pdfplumber"
        except Exception as e:
            content.full_text = f"Error reading PDF: {str(e)}"

        # Post-process
        self._extract_sections(content)
        self._extract_formulas(content)
        self._extract_references(content)

        return content

    def _extract_sections(self, content: ExtractedContent) -> None:
        """Extract section headings and content."""
        text = content.full_text

        # Common section patterns
        section_patterns = [
            r"(?:^|\n)(?:\d+\.?\s+)?(?:Abstract|ABSTRACT)\s*\n(.*?)(?=\n(?:\d+\.?\s+)?(?:Introduction|INTRODUCTION))",
            r"(?:^|\n)(?:\d+\.?\s+)?(?:Introduction|INTRODUCTION)\s*\n(.*?)(?=\n(?:\d+\.?\s+)?(?:Related|Method|Approach))",
            r"(?:^|\n)(?:\d+\.?\s+)?(?:Method|Methods|Methodology|APPROACH)\s*\n(.*?)(?=\n(?:\d+\.?\s+)?(?:Experiment|Result|Evaluation))",
            r"(?:^|\n)(?:\d+\.?\s+)?(?:Experiment|Experiments|Results|Evaluation)\s*\n(.*?)(?=\n(?:\d+\.?\s+)?(?:Conclusion|Discussion|Related))",
        ]
        section_names = ["abstract", "introduction", "method", "experiments"]

        for pattern, name in zip(section_patterns, section_names):
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                content.sections[name] = match.group(1).strip()[:2000]

        if not content.sections and text:
            # Fallback: just grab first 500 chars as abstract
            content.sections["full"] = text[:2000]

    def _extract_formulas(self, content: ExtractedContent) -> None:
        """Extract mathematical formulas."""
        text = content.full_text

        # LaTeX-style formulas
        patterns = [
            r"\$\$(.*?)\$\$",
            r"\$(.*?)\$",
            r"\\begin\{equation\}(.*?)\\end\{equation\}",
            r"\\begin\{align\}(.*?)\\end\{align\}",
            r"\\begin\{eqnarray\}(.*?)\\end\{eqnarray\}",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text, re.DOTALL)
            content.formulas.extend([m.strip() for m in matches[:10]])

    def _extract_references(self, content: ExtractedContent) -> None:
        """Extract reference citations."""
        text = content.full_text

        # Find reference section
        ref_match = re.search(r"(?:References|REFERENCES|Bibliography)\s*\n(.*?)$", text, re.DOTALL)
        if ref_match:
            ref_text = ref_match.group(1)
            # Extract individual references
            refs = re.findall(r"\[(\d+)\]\s*(.*?)(?=\[\d+\]|\Z)", ref_text, re.DOTALL)
            content.references = [f"[{num}] {ref.strip()[:200]}" for num, ref in refs[:20]]
        else:
            # Try inline citations
            citations = re.findall(r"\[(\d+(?:,\s*\d+)*)\]", text)
            if citations:
                content.references = list(set(c for c_list in citations for c in c_list.split(",")))[:20]
