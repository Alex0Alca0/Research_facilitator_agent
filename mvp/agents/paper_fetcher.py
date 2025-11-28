"""Paper Fetcher Agent - Downloads and parses papers (NO LLM)"""
from pathlib import Path
import json
from typing import Dict
from loguru import logger

from tools.arxiv_client import ArXivClient
from tools.pdf_parser import PDFParser
from config.settings import settings


class PaperFetcherAgent:
    """Agent that fetches and parses papers - NO LLM USED"""

    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or settings.papers_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.arxiv_client = ArXivClient()
        self.pdf_parser = PDFParser()

    def fetch(self, paper_url_or_id: str) -> Dict:
        """
        Fetch paper from ArXiv and parse PDF

        Args:
            paper_url_or_id: ArXiv URL or paper ID

        Returns:
            dict: Paper data with metadata and full text
        """
        # Extract clean paper ID
        paper_id = self.arxiv_client.extract_paper_id(paper_url_or_id)
        logger.info(f"Processing paper: {paper_id}")

        # Fetch metadata from ArXiv
        metadata = self.arxiv_client.fetch_paper(paper_id)

        # Download PDF
        pdf_path = self.output_dir / f"{paper_id}.pdf"
        self.arxiv_client.download_pdf(paper_id, str(pdf_path))

        # Parse PDF (NO LLM - pure text extraction)
        logger.info("Parsing PDF...")
        full_text, sections = self.pdf_parser.parse(pdf_path)

        # Combine metadata with parsed content
        paper_data = {
            **metadata,
            "full_text": full_text,
            "sections": sections,
            "metadata_stats": {
                "word_count": len(full_text.split()),
                "char_count": len(full_text),
                "num_sections": len(sections),
                "section_names": list(sections.keys())
            }
        }

        # Save to JSON
        json_path = self.output_dir / f"{paper_id}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(paper_data, f, indent=2, ensure_ascii=False)

        logger.success(f"Paper data saved: {json_path}")
        return paper_data
