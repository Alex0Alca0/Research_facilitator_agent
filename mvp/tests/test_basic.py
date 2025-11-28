"""Basic tests for MVP components"""
import sys
from pathlib import Path

# Add mvp to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.text_chunker import TextChunker
from tools.arxiv_client import ArXivClient


def test_text_chunker():
    """Test text chunking without LLM"""
    chunker = TextChunker()

    text = "This is sentence one. This is sentence two. This is sentence three. " * 50

    chunks = chunker.chunk(text, max_words=50)

    assert len(chunks) > 1, "Should create multiple chunks"
    assert all(len(chunk.split()) <= 60 for chunk in chunks), "Chunks should respect max_words (with overlap)"

    print(f"✓ Text chunker created {len(chunks)} chunks")


def test_arxiv_id_extraction():
    """Test ArXiv ID extraction"""
    test_cases = [
        ("https://arxiv.org/abs/2301.12345", "2301.12345"),
        ("https://arxiv.org/abs/2301.12345v2", "2301.12345"),
        ("https://arxiv.org/pdf/2301.12345.pdf", "2301.12345"),
        ("2301.12345", "2301.12345"),
        ("2301.12345v1", "2301.12345"),
    ]

    for input_val, expected in test_cases:
        result = ArXivClient.extract_paper_id(input_val)
        assert result == expected, f"Expected {expected}, got {result}"

    print(f"✓ ArXiv ID extraction works for all cases")


def test_imports():
    """Test that all modules can be imported"""
    try:
        from agents.paper_fetcher import PaperFetcherAgent
        from agents.processor import ProcessorAgent
        from agents.frontend_generator import FrontendGeneratorAgent
        from tools.pdf_parser import PDFParser
        from tools.gemini_client import GeminiClient
        from config.settings import settings

        print("✓ All modules import successfully")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


if __name__ == "__main__":
    print("Running basic tests...\n")

    try:
        test_imports()
        test_text_chunker()
        test_arxiv_id_extraction()

        print("\n✅ All basic tests passed!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)
