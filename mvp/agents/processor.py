"""Processor Agent - Summarizes and chunks paper content"""
from typing import Dict, List
from pathlib import Path
import json
from loguru import logger

from tools.gemini_client import GeminiClient
from tools.text_chunker import TextChunker
from config.settings import settings


class ProcessorAgent:
    """Process paper: Summarize (LLM) + Chunk (Python)"""

    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or settings.processed_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Use Gemini 1.5 Flash for summarization (fast + cheap)
        self.gemini = GeminiClient(model=settings.summarization_model)

        # Use Python for chunking (NO LLM)
        self.chunker = TextChunker()

    def process(self, paper_data: Dict) -> List[Dict]:
        """
        Process paper: summarize sections, then chunk

        Args:
            paper_data: Paper data from fetcher

        Returns:
            List of chunks with summaries
        """
        paper_id = paper_data["paper_id"]
        logger.info(f"Processing paper: {paper_id}")

        chunks = []

        # Process abstract (if available)
        if paper_data.get("abstract"):
            logger.info("Processing abstract...")
            chunk = self._create_chunk(
                chunk_id="chunk_0",
                section="abstract",
                title="Abstract",
                text=paper_data["abstract"],
                paper_id=paper_id
            )
            chunks.append(chunk)

        # Process each section from PDF
        for idx, (section_name, section_text) in enumerate(paper_data["sections"].items(), start=1):
            if not section_text or len(section_text.strip()) < 100:
                logger.debug(f"Skipping short section: {section_name}")
                continue

            logger.info(f"Processing section: {section_name}")
            chunk = self._create_chunk(
                chunk_id=f"chunk_{idx}",
                section=section_name,
                title=section_name.replace("_", " ").title(),
                text=section_text,
                paper_id=paper_id
            )
            chunks.append(chunk)

        # If no sections found, chunk the full text
        if len(chunks) <= 1 and paper_data.get("full_text"):
            logger.warning("No clear sections found, chunking full text")
            text_chunks = self.chunker.chunk(
                paper_data["full_text"],
                max_words=settings.chunk_max_words
            )

            for idx, text in enumerate(text_chunks[:settings.max_chunks_per_paper]):
                chunk = self._create_chunk(
                    chunk_id=f"chunk_{idx}",
                    section=f"part_{idx + 1}",
                    title=f"Part {idx + 1}",
                    text=text,
                    paper_id=paper_id
                )
                chunks.append(chunk)

        # Save chunks
        output_path = self.output_dir / f"{paper_id}_chunks.json"
        output_data = {
            "paper_id": paper_id,
            "title": paper_data["title"],
            "authors": paper_data["authors"],
            "published": paper_data["published"],
            "arxiv_url": paper_data["arxiv_url"],
            "chunks": chunks
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        logger.success(f"Created {len(chunks)} chunks: {output_path}")
        return chunks

    def _create_chunk(
        self,
        chunk_id: str,
        section: str,
        title: str,
        text: str,
        paper_id: str
    ) -> Dict:
        """Create a single chunk with summary (uses LLM)"""
        logger.debug(f"Creating chunk: {title}")

        # Summarize using Gemini (THIS IS WHERE WE USE LLM)
        summary = self.gemini.summarize(
            text=text,
            max_words=settings.summary_max_words,
            focus="key findings and contributions"
        )

        # Extract key terms using Gemini
        key_terms = self.gemini.extract_key_terms(text, max_terms=5)

        return {
            "id": chunk_id,
            "section": section,
            "title": title,
            "summary": summary,
            "full_text": text,
            "metadata": {
                "word_count": len(text.split()),
                "char_count": len(text),
                "key_terms": key_terms
            }
        }
