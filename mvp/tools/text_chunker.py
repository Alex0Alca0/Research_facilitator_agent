"""Text Chunker - Chunks text using Python logic (NO LLM)"""
from typing import List
import re


class TextChunker:
    """Chunk text using Python logic (NO LLM)"""

    def chunk(self, text: str, max_words: int = 500, overlap: int = 50) -> List[str]:
        """
        Chunk text into segments with overlap

        Args:
            text: Text to chunk
            max_words: Maximum words per chunk
            overlap: Number of overlapping words between chunks

        Returns:
            List of text chunks
        """
        # Split into sentences
        sentences = self._split_sentences(text)

        chunks = []
        current_chunk = []
        current_word_count = 0

        for sentence in sentences:
            sentence_words = len(sentence.split())

            # If adding this sentence exceeds max_words, start new chunk
            if current_word_count + sentence_words > max_words and current_chunk:
                # Save current chunk
                chunks.append(" ".join(current_chunk))

                # Start new chunk with overlap
                overlap_sentences = current_chunk[-3:] if len(current_chunk) > 3 else current_chunk
                current_chunk = overlap_sentences
                current_word_count = sum(len(s.split()) for s in current_chunk)

            current_chunk.append(sentence)
            current_word_count += sentence_words

        # Add last chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting (improved version could use nltk)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def chunk_by_paragraphs(self, text: str, max_paragraphs: int = 3) -> List[str]:
        """Chunk by paragraphs"""
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = []

        for para in paragraphs:
            if not para.strip():
                continue

            current_chunk.append(para)

            if len(current_chunk) >= max_paragraphs:
                chunks.append("\n\n".join(current_chunk))
                current_chunk = []

        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        return chunks
