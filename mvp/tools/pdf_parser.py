"""PDF Parser - Extracts text from PDFs without using LLM"""
import PyPDF2
import pdfplumber
from pathlib import Path
from typing import Tuple, Dict
import re
from loguru import logger


class PDFParser:
    """Parse PDF files without using any LLM"""

    def parse(self, pdf_path: Path) -> Tuple[str, Dict[str, str]]:
        """
        Parse PDF and extract text + sections

        Args:
            pdf_path: Path to PDF file

        Returns:
            (full_text, sections_dict)
        """
        logger.info(f"Parsing PDF: {pdf_path}")

        # Try pdfplumber first (better quality)
        try:
            full_text = self._extract_with_pdfplumber(pdf_path)
            logger.info("Successfully extracted with pdfplumber")
        except Exception as e:
            logger.warning(f"pdfplumber failed: {e}, trying PyPDF2")
            try:
                full_text = self._extract_with_pypdf2(pdf_path)
                logger.info("Successfully extracted with PyPDF2")
            except Exception as e2:
                logger.error(f"Both extraction methods failed: {e2}")
                raise

        # Parse sections using heuristics (NO LLM)
        sections = self._parse_sections(full_text)

        return full_text, sections

    def _extract_with_pdfplumber(self, pdf_path: Path) -> str:
        """Extract text using pdfplumber"""
        text_parts = []

        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)

        return "\n\n".join(text_parts)

    def _extract_with_pypdf2(self, pdf_path: Path) -> str:
        """Extract text using PyPDF2"""
        text_parts = []

        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)

        return "\n\n".join(text_parts)

    def _parse_sections(self, text: str) -> Dict[str, str]:
        """
        Parse sections using heuristics (NO LLM)

        Looks for common section headers:
        - Abstract
        - Introduction
        - Related Work / Background
        - Method / Methodology / Approach
        - Results / Experiments
        - Discussion
        - Conclusion
        - References
        """
        sections = {}

        # Define section patterns (case-insensitive)
        section_patterns = {
            "abstract": r"\n\s*Abstract\s*\n",
            "introduction": r"\n\s*(?:\d+\.?\s+)?Introduction\s*\n",
            "related_work": r"\n\s*(?:\d+\.?\s+)?(?:Related Work|Background|Literature Review)\s*\n",
            "method": r"\n\s*(?:\d+\.?\s+)?(?:Method|Methodology|Approach|Proposed Method)\s*\n",
            "results": r"\n\s*(?:\d+\.?\s+)?(?:Results|Experiments|Evaluation)\s*\n",
            "discussion": r"\n\s*(?:\d+\.?\s+)?Discussion\s*\n",
            "conclusion": r"\n\s*(?:\d+\.?\s+)?(?:Conclusion|Conclusions)\s*\n",
            "references": r"\n\s*(?:References|Bibliography)\s*\n"
        }

        # Find all section boundaries
        boundaries = []
        for section_name, pattern in section_patterns.items():
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            for match in matches:
                boundaries.append((match.start(), section_name))

        # Sort boundaries by position
        boundaries.sort(key=lambda x: x[0])

        # Extract text between boundaries
        for i, (start_pos, section_name) in enumerate(boundaries):
            if i < len(boundaries) - 1:
                end_pos = boundaries[i + 1][0]
            else:
                end_pos = len(text)

            section_text = text[start_pos:end_pos].strip()

            # Remove the header from the section text
            section_text = re.sub(
                section_patterns[section_name],
                "",
                section_text,
                count=1,
                flags=re.IGNORECASE
            ).strip()

            sections[section_name] = section_text

        logger.info(f"Parsed sections: {list(sections.keys())}")
        return sections
