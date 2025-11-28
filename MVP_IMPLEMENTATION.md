# Research Facilitator Agent - MVP Implementation

## Overview

This MVP demonstrates the core pipeline: **Paper → Process → Display**

```
User Input → Paper Fetcher → Processor → Frontend Generator → React Preview
```

## Tech Stack

- **Framework**: Google Generative AI SDK (ADK)
- **Frontend Generation**: Gemini 2.0 Flash (specifically for React code)
- **Other Tasks**: Gemini 1.5 Flash (summarization, analysis)
- **PDF Processing**: PyPDF2 + pdfplumber (NO LLM)
- **Chunking**: Python code (NO LLM)
- **Frontend**: React + Tailwind CSS
- **Preview**: Vite dev server

## Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    MVP WORKFLOW                            │
└────────────────────────────────────────────────────────────┘

     [User Input: Paper URL]
              │
              ▼
    ┌──────────────────────┐
    │  Paper Fetcher       │  ← ArXiv API + PDF Parsing
    │  (No LLM)            │     (PyPDF2/pdfplumber)
    └──────────┬───────────┘
               │ {paper_data.json}
               ▼
    ┌──────────────────────┐
    │  Processor           │  ← Gemini 1.5 Flash
    │  - Summarizer        │     (Summarization only)
    │  - Chunker (No LLM)  │     Python chunking
    └──────────┬───────────┘
               │ {chunks.json}
               ▼
    ┌──────────────────────┐
    │  Frontend Generator  │  ← Gemini 2.0 Flash
    │  (React)             │     (React component generation)
    └──────────┬───────────┘
               │ {App.jsx + components}
               ▼
    ┌──────────────────────┐
    │  React Preview       │  ← Vite dev server
    │  (localhost:5173)    │     Manual review
    └──────────────────────┘
```

## Project Structure

```
research-facilitator-agent/
├── mvp/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── paper_fetcher.py        # Agent 1: Fetch paper (NO LLM)
│   │   ├── processor.py            # Agent 2: Summarize + chunk
│   │   └── frontend_generator.py   # Agent 3: Generate React
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── arxiv_client.py         # ArXiv API wrapper
│   │   ├── pdf_parser.py           # PDF extraction (NO LLM)
│   │   ├── text_chunker.py         # Python chunking (NO LLM)
│   │   └── gemini_client.py        # Gemini wrapper
│   │
│   ├── output/
│   │   ├── papers/                 # Downloaded PDFs + JSON
│   │   ├── processed/              # Chunks JSON
│   │   └── frontend/               # Generated React app
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py             # Configuration
│   │
│   ├── main.py                     # MVP orchestrator
│   └── requirements.txt
│
├── .env                             # API keys
├── .gitignore
└── MVP_IMPLEMENTATION.md            # This file
```

## Setup Instructions

### 1. Prerequisites

```bash
# Python 3.11+
python --version

# Node.js 18+ (for React preview)
node --version
npm --version
```

### 2. Installation

```bash
# Clone repo
cd research-facilitator-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r mvp/requirements.txt

# Install Node.js dependencies (for preview)
cd mvp/output/frontend
npm install
cd ../../..
```

### 3. Environment Configuration

Create `.env` file:

```bash
# Google AI API Key (get from https://makersuite.google.com/app/apikey)
GOOGLE_API_KEY=your_api_key_here

# Model Configuration
SUMMARIZATION_MODEL=gemini-1.5-flash
FRONTEND_MODEL=gemini-2.0-flash-exp

# Output Configuration
OUTPUT_DIR=mvp/output
LOG_LEVEL=INFO
```

### 4. Dependencies

**`mvp/requirements.txt`:**

```
# Google Generative AI SDK
google-generativeai>=0.4.0

# PDF Processing (NO LLM)
PyPDF2>=3.0.0
pdfplumber>=0.10.0

# ArXiv API
arxiv>=2.0.0

# Utilities
python-dotenv>=1.0.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
loguru>=0.7.0

# CLI
click>=8.1.0
rich>=13.0.0

# Testing
pytest>=7.4.0
```

## Implementation Details

### Agent 1: Paper Fetcher (No LLM)

**Purpose**: Download and parse papers from ArXiv

**File**: `mvp/agents/paper_fetcher.py`

```python
import arxiv
from pathlib import Path
import json
from typing import Dict
from tools.pdf_parser import PDFParser
from loguru import logger

class PaperFetcherAgent:
    """Agent that fetches and parses papers - NO LLM USED"""

    def __init__(self, output_dir: str = "mvp/output/papers"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.pdf_parser = PDFParser()

    def fetch(self, paper_url: str) -> Dict:
        """
        Fetch paper from ArXiv and parse PDF

        Args:
            paper_url: ArXiv URL (e.g., https://arxiv.org/abs/2301.12345)

        Returns:
            dict: Paper data with metadata and full text
        """
        logger.info(f"Fetching paper: {paper_url}")

        # Extract paper ID
        paper_id = self._extract_paper_id(paper_url)

        # Search ArXiv
        search = arxiv.Search(id_list=[paper_id])
        paper = next(search.results())

        logger.info(f"Found: {paper.title}")

        # Download PDF
        pdf_path = self.output_dir / f"{paper_id}.pdf"
        paper.download_pdf(filename=str(pdf_path))
        logger.info(f"Downloaded PDF: {pdf_path}")

        # Parse PDF (NO LLM - pure text extraction)
        full_text, sections = self.pdf_parser.parse(pdf_path)

        # Prepare paper data
        paper_data = {
            "paper_id": paper_id,
            "title": paper.title,
            "authors": [author.name for author in paper.authors],
            "abstract": paper.summary,
            "published": paper.published.isoformat(),
            "pdf_url": paper.pdf_url,
            "arxiv_url": paper.entry_id,
            "full_text": full_text,
            "sections": sections,
            "metadata": {
                "word_count": len(full_text.split()),
                "page_count": len(full_text) // 3000  # Rough estimate
            }
        }

        # Save to JSON
        json_path = self.output_dir / f"{paper_id}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(paper_data, f, indent=2, ensure_ascii=False)

        logger.success(f"Paper data saved: {json_path}")
        return paper_data

    def _extract_paper_id(self, url: str) -> str:
        """Extract paper ID from ArXiv URL"""
        # Handle various URL formats
        if "arxiv.org/abs/" in url:
            return url.split("/abs/")[-1].split("v")[0]
        elif "arxiv.org/pdf/" in url:
            return url.split("/pdf/")[-1].replace(".pdf", "").split("v")[0]
        else:
            return url  # Assume it's already an ID
```

### Tool: PDF Parser (No LLM)

**File**: `mvp/tools/pdf_parser.py`

```python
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

        Returns:
            (full_text, sections_dict)
        """
        logger.info(f"Parsing PDF: {pdf_path}")

        # Try pdfplumber first (better quality)
        try:
            full_text = self._extract_with_pdfplumber(pdf_path)
        except Exception as e:
            logger.warning(f"pdfplumber failed: {e}, trying PyPDF2")
            full_text = self._extract_with_pypdf2(pdf_path)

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

        # Define section patterns
        section_patterns = {
            "abstract": r"\n\s*Abstract\s*\n",
            "introduction": r"\n\s*(?:\d+\.?\s+)?Introduction\s*\n",
            "related_work": r"\n\s*(?:\d+\.?\s+)?(?:Related Work|Background|Literature Review)\s*\n",
            "method": r"\n\s*(?:\d+\.?\s+)?(?:Method|Methodology|Approach|Proposed Method)\s*\n",
            "results": r"\n\s*(?:\d+\.?\s+)?(?:Results|Experiments|Evaluation)\s*\n",
            "discussion": r"\n\s*(?:\d+\.?\s+)?Discussion\s*\n",
            "conclusion": r"\n\s*(?:\d+\.?\s+)?Conclusion\s*\n",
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
            sections[section_name] = section_text

        logger.info(f"Parsed sections: {list(sections.keys())}")
        return sections
```

### Agent 2: Processor (Gemini 1.5 Flash for Summarization)

**File**: `mvp/agents/processor.py`

```python
from typing import Dict, List
from pathlib import Path
import json
from tools.gemini_client import GeminiClient
from tools.text_chunker import TextChunker
from loguru import logger

class ProcessorAgent:
    """Process paper: Summarize (LLM) + Chunk (Python)"""

    def __init__(self, output_dir: str = "mvp/output/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Use Gemini 1.5 Flash for summarization (fast + cheap)
        self.gemini = GeminiClient(model="gemini-1.5-flash")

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
        logger.info(f"Processing paper: {paper_data['paper_id']}")

        chunks = []

        # Process abstract (if available)
        if paper_data.get("abstract"):
            chunk = self._create_chunk(
                chunk_id="chunk_0",
                section="abstract",
                title="Abstract",
                text=paper_data["abstract"],
                paper_id=paper_data["paper_id"]
            )
            chunks.append(chunk)

        # Process each section
        for idx, (section_name, section_text) in enumerate(paper_data["sections"].items(), start=1):
            if not section_text or len(section_text.strip()) < 100:
                continue

            chunk = self._create_chunk(
                chunk_id=f"chunk_{idx}",
                section=section_name,
                title=section_name.replace("_", " ").title(),
                text=section_text,
                paper_id=paper_data["paper_id"]
            )
            chunks.append(chunk)

        # If no sections found, chunk the full text
        if len(chunks) <= 1:
            logger.warning("No clear sections found, chunking full text")
            text_chunks = self.chunker.chunk(paper_data["full_text"], max_words=500)

            for idx, text in enumerate(text_chunks):
                chunk = self._create_chunk(
                    chunk_id=f"chunk_{idx}",
                    section=f"part_{idx + 1}",
                    title=f"Part {idx + 1}",
                    text=text,
                    paper_id=paper_data["paper_id"]
                )
                chunks.append(chunk)

        # Save chunks
        output_path = self.output_dir / f"{paper_data['paper_id']}_chunks.json"
        output_data = {
            "paper_id": paper_data["paper_id"],
            "title": paper_data["title"],
            "chunks": chunks
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        logger.success(f"Created {len(chunks)} chunks: {output_path}")
        return chunks

    def _create_chunk(self, chunk_id: str, section: str,
                     title: str, text: str, paper_id: str) -> Dict:
        """Create a single chunk with summary (uses LLM)"""
        logger.info(f"Creating chunk: {title}")

        # Summarize using Gemini (THIS IS WHERE WE USE LLM)
        summary = self.gemini.summarize(
            text=text,
            max_words=150,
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
```

### Tool: Text Chunker (No LLM)

**File**: `mvp/tools/text_chunker.py`

```python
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
                overlap_sentences = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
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
        # Simple sentence splitting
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
```

### Tool: Gemini Client

**File**: `mvp/tools/gemini_client.py`

```python
import google.generativeai as genai
import os
from typing import List, Optional
from loguru import logger
import json

class GeminiClient:
    """Wrapper for Google Gemini API"""

    def __init__(self, model: str = "gemini-1.5-flash"):
        """
        Initialize Gemini client

        Args:
            model: Model name (gemini-1.5-flash, gemini-2.0-flash-exp, etc.)
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")

        genai.configure(api_key=api_key)
        self.model_name = model
        self.model = genai.GenerativeModel(model)
        logger.info(f"Initialized Gemini client with model: {model}")

    def summarize(self, text: str, max_words: int = 150, focus: str = "") -> str:
        """
        Summarize text

        Args:
            text: Text to summarize
            max_words: Maximum words in summary
            focus: What to focus on in summary

        Returns:
            Summary text
        """
        prompt = f"""
        Summarize the following text in approximately {max_words} words.
        {f'Focus on: {focus}' if focus else ''}

        Text:
        {text}

        Provide a clear, concise summary that captures the main points.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return f"Summary unavailable: {str(e)}"

    def extract_key_terms(self, text: str, max_terms: int = 5) -> List[str]:
        """
        Extract key terms from text

        Args:
            text: Text to analyze
            max_terms: Maximum number of terms

        Returns:
            List of key terms
        """
        prompt = f"""
        Extract the {max_terms} most important technical terms or keywords from this text.

        Text:
        {text}

        Respond with ONLY a JSON array of strings, like: ["term1", "term2", "term3"]
        """

        try:
            response = self.model.generate_content(prompt)
            result = response.text.strip()

            # Extract JSON from response
            if result.startswith("```json"):
                result = result[7:]
            if result.startswith("```"):
                result = result[3:]
            if result.endswith("```"):
                result = result[:-3]

            terms = json.loads(result.strip())
            return terms[:max_terms]
        except Exception as e:
            logger.error(f"Key term extraction failed: {e}")
            return []

    def generate_react_component(self, specification: str, chunks: List[dict]) -> str:
        """
        Generate React component (used by FrontendGenerator)

        Args:
            specification: Component requirements
            chunks: Paper chunks to display

        Returns:
            React component code
        """
        chunks_json = json.dumps(chunks, indent=2)

        prompt = f"""
        Generate a React component based on this specification:

        {specification}

        Data to display:
        {chunks_json}

        Requirements:
        - Use React with hooks (functional components)
        - Use Tailwind CSS for styling
        - Make it responsive
        - Include expand/collapse functionality
        - Clean, modern design
        - No external dependencies beyond React

        Provide ONLY the complete React component code, no explanations.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"React generation failed: {e}")
            raise
```

### Agent 3: Frontend Generator (Gemini 2.0 Flash)

**File**: `mvp/agents/frontend_generator.py`

```python
from typing import Dict, List
from pathlib import Path
from tools.gemini_client import GeminiClient
from loguru import logger
import json
import re

class FrontendGeneratorAgent:
    """Generate React frontend using Gemini 2.0 Flash"""

    def __init__(self, output_dir: str = "mvp/output/frontend"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Use Gemini 2.0 Flash specifically for code generation
        self.gemini = GeminiClient(model="gemini-2.0-flash-exp")

    def generate(self, paper_data: Dict, chunks: List[Dict]) -> Path:
        """
        Generate React application

        Args:
            paper_data: Original paper metadata
            chunks: Processed chunks

        Returns:
            Path to generated frontend directory
        """
        logger.info(f"Generating frontend for: {paper_data['title']}")

        paper_id = paper_data["paper_id"]
        frontend_dir = self.output_dir / paper_id
        frontend_dir.mkdir(exist_ok=True)

        # Generate React components
        self._generate_app_component(frontend_dir, paper_data, chunks)
        self._generate_paper_card(frontend_dir)
        self._generate_package_json(frontend_dir, paper_id)
        self._generate_index_html(frontend_dir, paper_data)
        self._generate_vite_config(frontend_dir)

        logger.success(f"Frontend generated: {frontend_dir}")
        return frontend_dir

    def _generate_app_component(self, frontend_dir: Path, paper_data: Dict, chunks: List[Dict]):
        """Generate main App.jsx using Gemini 2.0 Flash"""
        logger.info("Generating App.jsx with Gemini 2.0 Flash...")

        specification = f"""
        Create a React App component that displays a research paper with these features:

        Title: {paper_data['title']}
        Authors: {', '.join(paper_data['authors'])}
        Published: {paper_data['published']}

        The app should:
        1. Show paper metadata at the top (title, authors, date)
        2. Display {len(chunks)} sections in a responsive grid (2 columns on desktop, 1 on mobile)
        3. Each section is a card with:
           - Section title
           - Summary (visible by default)
           - "Read More" button to expand full text
           - Key terms as tags
        4. Use Tailwind CSS for styling
        5. Smooth animations for expand/collapse
        6. Clean, academic look

        The chunks data will be imported from './data.json'
        """

        # Generate component using Gemini 2.0 Flash
        component_code = self.gemini.generate_react_component(specification, chunks)

        # Extract code from markdown if present
        component_code = self._extract_code(component_code)

        # Save App.jsx
        app_path = frontend_dir / "src" / "App.jsx"
        app_path.parent.mkdir(exist_ok=True)

        with open(app_path, "w", encoding="utf-8") as f:
            f.write(component_code)

        # Save chunks data
        data_path = frontend_dir / "src" / "data.json"
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump({
                "paper": paper_data,
                "chunks": chunks
            }, f, indent=2, ensure_ascii=False)

        logger.info(f"Generated: {app_path}")

    def _generate_paper_card(self, frontend_dir: Path):
        """Generate PaperCard component"""
        card_code = """
import { useState } from 'react';

export default function PaperCard({ chunk }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <h3 className="text-xl font-semibold mb-3 text-gray-900">
        {chunk.title}
      </h3>

      <p className="text-gray-700 mb-4 leading-relaxed">
        {chunk.summary}
      </p>

      {chunk.metadata.key_terms && chunk.metadata.key_terms.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-4">
          {chunk.metadata.key_terms.map((term, idx) => (
            <span
              key={idx}
              className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm"
            >
              {term}
            </span>
          ))}
        </div>
      )}

      <button
        onClick={() => setExpanded(!expanded)}
        className="text-blue-600 hover:text-blue-800 font-medium transition-colors"
      >
        {expanded ? '← Show Less' : 'Read More →'}
      </button>

      {expanded && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <p className="text-gray-600 text-sm leading-relaxed whitespace-pre-wrap">
            {chunk.full_text}
          </p>
        </div>
      )}

      <div className="mt-4 text-sm text-gray-500">
        {chunk.metadata.word_count} words
      </div>
    </div>
  );
}
"""
        card_path = frontend_dir / "src" / "components" / "PaperCard.jsx"
        card_path.parent.mkdir(parents=True, exist_ok=True)

        with open(card_path, "w", encoding="utf-8") as f:
            f.write(card_code)

    def _generate_package_json(self, frontend_dir: Path, paper_id: str):
        """Generate package.json"""
        package_json = {
            "name": f"research-paper-{paper_id}",
            "private": True,
            "version": "0.0.0",
            "type": "module",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            },
            "dependencies": {
                "react": "^18.2.0",
                "react-dom": "^18.2.0"
            },
            "devDependencies": {
                "@types/react": "^18.2.43",
                "@types/react-dom": "^18.2.17",
                "@vitejs/plugin-react": "^4.2.1",
                "autoprefixer": "^10.4.16",
                "postcss": "^8.4.32",
                "tailwindcss": "^3.4.0",
                "vite": "^5.0.8"
            }
        }

        with open(frontend_dir / "package.json", "w") as f:
            json.dump(package_json, f, indent=2)

    def _generate_index_html(self, frontend_dir: Path, paper_data: Dict):
        """Generate index.html"""
        html = f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{paper_data['title']}</title>
    <meta name="description" content="{paper_data['abstract'][:200]}..." />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""
        with open(frontend_dir / "index.html", "w", encoding="utf-8") as f:
            f.write(html)

    def _generate_vite_config(self, frontend_dir: Path):
        """Generate vite.config.js"""
        config = """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
"""
        with open(frontend_dir / "vite.config.js", "w") as f:
            f.write(config)

    def _extract_code(self, text: str) -> str:
        """Extract code from markdown code blocks"""
        # Remove markdown code blocks
        if "```" in text:
            # Extract content between first ``` and last ```
            pattern = r"```(?:jsx|javascript|js)?\n(.*?)```"
            matches = re.findall(pattern, text, re.DOTALL)
            if matches:
                return matches[0].strip()

        return text.strip()
```

### Main Orchestrator

**File**: `mvp/main.py`

```python
import asyncio
import sys
from pathlib import Path
import subprocess
from loguru import logger
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from agents.paper_fetcher import PaperFetcherAgent
from agents.processor import ProcessorAgent
from agents.frontend_generator import FrontendGeneratorAgent

console = Console()

@click.command()
@click.option("--paper", required=True, help="ArXiv paper URL or ID")
@click.option("--output", default="mvp/output", help="Output directory")
def main(paper: str, output: str):
    """
    Research Facilitator Agent - MVP

    Fetch a paper, process it, and generate a React frontend.
    """
    console.print("\n[bold blue]🚀 Research Facilitator Agent - MVP[/bold blue]\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:

        # Step 1: Fetch paper
        task1 = progress.add_task("📄 Fetching paper from ArXiv...", total=None)
        try:
            fetcher = PaperFetcherAgent(output_dir=f"{output}/papers")
            paper_data = fetcher.fetch(paper)
            progress.update(task1, completed=True)
            console.print(f"[green]✓[/green] Fetched: {paper_data['title']}\n")
        except Exception as e:
            console.print(f"[red]✗ Failed to fetch paper: {e}[/red]")
            sys.exit(1)

        # Step 2: Process paper
        task2 = progress.add_task("⚙️  Processing and chunking...", total=None)
        try:
            processor = ProcessorAgent(output_dir=f"{output}/processed")
            chunks = processor.process(paper_data)
            progress.update(task2, completed=True)
            console.print(f"[green]✓[/green] Created {len(chunks)} chunks\n")
        except Exception as e:
            console.print(f"[red]✗ Failed to process paper: {e}[/red]")
            sys.exit(1)

        # Step 3: Generate frontend
        task3 = progress.add_task("🎨 Generating React frontend...", total=None)
        try:
            generator = FrontendGeneratorAgent(output_dir=f"{output}/frontend")
            frontend_dir = generator.generate(paper_data, chunks)
            progress.update(task3, completed=True)
            console.print(f"[green]✓[/green] Generated frontend: {frontend_dir}\n")
        except Exception as e:
            console.print(f"[red]✗ Failed to generate frontend: {e}[/red]")
            sys.exit(1)

    # Step 4: Setup and preview
    console.print("[bold]📦 Setting up preview...[/bold]")

    try:
        # Install dependencies
        console.print("Installing npm dependencies...")
        subprocess.run(
            ["npm", "install"],
            cwd=frontend_dir,
            check=True,
            capture_output=True
        )

        console.print("\n[bold green]✅ MVP Complete![/bold green]\n")
        console.print(f"[bold]Frontend location:[/bold] {frontend_dir}")
        console.print("\n[bold]To preview:[/bold]")
        console.print(f"  cd {frontend_dir}")
        console.print("  npm run dev")
        console.print("\n[bold]Then open:[/bold] http://localhost:5173\n")

        # Ask if user wants to start server
        if click.confirm("Start preview server now?", default=True):
            console.print("\n[bold blue]Starting Vite dev server...[/bold blue]")
            subprocess.run(["npm", "run", "dev"], cwd=frontend_dir)

    except Exception as e:
        console.print(f"[red]✗ Setup failed: {e}[/red]")
        console.print(f"\nYou can manually run:")
        console.print(f"  cd {frontend_dir}")
        console.print("  npm install")
        console.print("  npm run dev")

if __name__ == "__main__":
    # Configure logger
    logger.add(
        "mvp/logs/mvp_{time}.log",
        rotation="1 day",
        retention="7 days",
        level="INFO"
    )

    main()
```

## Usage

### Basic Usage

```bash
# Activate virtual environment
source venv/bin/activate

# Run MVP with ArXiv URL
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"

# Or with just the paper ID
python mvp/main.py --paper "2301.12345"

# Custom output directory
python mvp/main.py --paper "2301.12345" --output "custom_output"
```

### Expected Output

```
🚀 Research Facilitator Agent - MVP

📄 Fetching paper from ArXiv...
✓ Fetched: Attention Is All You Need

⚙️  Processing and chunking...
✓ Created 7 chunks

🎨 Generating React frontend...
✓ Generated frontend: mvp/output/frontend/2301.12345

📦 Setting up preview...
Installing npm dependencies...

✅ MVP Complete!

Frontend location: mvp/output/frontend/2301.12345

To preview:
  cd mvp/output/frontend/2301.12345
  npm run dev

Then open: http://localhost:5173
```

### Manual Preview

```bash
# Navigate to generated frontend
cd mvp/output/frontend/2301.12345

# Install dependencies (first time only)
npm install

# Start dev server
npm run dev

# Open browser
# http://localhost:5173
```

## Testing

### Test Individual Agents

```bash
# Test paper fetcher
python -c "
from mvp.agents.paper_fetcher import PaperFetcherAgent
fetcher = PaperFetcherAgent()
paper = fetcher.fetch('2301.12345')
print(f'Fetched: {paper[\"title\"]}')
"

# Test processor
python -c "
import json
from mvp.agents.processor import ProcessorAgent
with open('mvp/output/papers/2301.12345.json') as f:
    paper = json.load(f)
processor = ProcessorAgent()
chunks = processor.process(paper)
print(f'Created {len(chunks)} chunks')
"
```

### Pytest Tests

Create `mvp/tests/test_mvp.py`:

```python
import pytest
from agents.paper_fetcher import PaperFetcherAgent
from agents.processor import ProcessorAgent
from tools.text_chunker import TextChunker

def test_paper_fetcher():
    """Test paper fetching"""
    fetcher = PaperFetcherAgent()
    paper = fetcher.fetch("2301.12345")

    assert paper["paper_id"] == "2301.12345"
    assert "title" in paper
    assert "abstract" in paper
    assert len(paper["full_text"]) > 0

def test_text_chunker():
    """Test text chunking without LLM"""
    chunker = TextChunker()
    text = "This is sentence one. This is sentence two. " * 100

    chunks = chunker.chunk(text, max_words=50)

    assert len(chunks) > 1
    assert all(len(chunk.split()) <= 60 for chunk in chunks)  # Some overlap allowed

def test_processor():
    """Test processor agent"""
    # Mock paper data
    paper_data = {
        "paper_id": "test",
        "title": "Test Paper",
        "abstract": "Test abstract",
        "sections": {
            "introduction": "Test introduction text here." * 20
        }
    }

    processor = ProcessorAgent()
    chunks = processor.process(paper_data)

    assert len(chunks) > 0
    assert all("summary" in chunk for chunk in chunks)
```

Run tests:

```bash
pytest mvp/tests/
```

## Troubleshooting

### Common Issues

**1. API Key Error**
```
ValueError: GOOGLE_API_KEY environment variable not set
```
Solution: Set your API key in `.env` file

**2. PDF Parsing Failed**
```
pdfplumber failed: ..., trying PyPDF2
```
Solution: This is normal fallback behavior. If both fail, the PDF may be scanned (try OCR)

**3. Rate Limiting**
```
ResourceExhausted: 429 Quota exceeded
```
Solution: Wait a few seconds and retry. Consider adding retry logic.

**4. Frontend Build Failed**
```
npm install failed
```
Solution: Ensure Node.js 18+ is installed: `node --version`

## Next Steps

After MVP works:

1. **Add Multiple Papers**: Process 5-10 papers in one run
2. **Add Caching**: Cache summaries to avoid re-processing
3. **Add Validation**: Simple quality checks
4. **Improve UI**: Better React components
5. **Add Search**: Search across papers

## Model Usage Summary

| Component | Model | Why |
|-----------|-------|-----|
| Paper Fetcher | None (ArXiv API + PDF parser) | No LLM needed |
| Text Chunking | None (Python logic) | No LLM needed |
| Summarization | Gemini 1.5 Flash | Fast, cheap, good quality |
| Key Terms | Gemini 1.5 Flash | Fast extraction |
| React Generation | Gemini 2.0 Flash Exp | Best code generation |
| Preview | Vite | Dev server |

## Cost Estimate

For processing 1 paper:
- Summarization: ~5,000 tokens input + 500 output × 7 sections ≈ $0.02
- Key terms: ~1,000 tokens × 7 sections ≈ $0.003
- React generation: ~10,000 tokens input + 2,000 output ≈ $0.01

**Total per paper: ~$0.03**

## Performance

Expected times:
- Paper fetch: 5-10 seconds
- PDF parsing: 2-5 seconds
- Summarization (7 chunks): 15-30 seconds
- React generation: 10-15 seconds
- **Total: ~1 minute per paper**

---

**Ready to start?** Run:

```bash
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"
```
