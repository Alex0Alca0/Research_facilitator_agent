"""Gemini Client - Wrapper for Google Gemini API"""
import google.generativeai as genai
import os
from typing import List, Optional, Dict
from loguru import logger
import json
import re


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
{text[:2000]}

Respond with ONLY a JSON array of strings, like: ["term1", "term2", "term3"]
No explanation, just the JSON array.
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

            result = result.strip()

            terms = json.loads(result)
            return terms[:max_terms]
        except Exception as e:
            logger.error(f"Key term extraction failed: {e}")
            return []

    def generate_react_component(
        self,
        paper_title: str,
        paper_authors: List[str],
        chunks: List[Dict]
    ) -> str:
        """
        Generate React component for paper display

        Args:
            paper_title: Title of the paper
            paper_authors: List of authors
            chunks: Paper chunks to display

        Returns:
            React component code
        """
        chunks_summary = []
        for chunk in chunks[:5]:  # Show first 5 in prompt
            chunks_summary.append({
                "title": chunk["title"],
                "summary": chunk["summary"][:100] + "...",
                "key_terms": chunk["metadata"].get("key_terms", [])
            })

        prompt = f"""
Generate a complete React application (App.jsx) that displays a research paper.

Paper Information:
- Title: {paper_title}
- Authors: {', '.join(paper_authors[:5])}
- Number of sections: {len(chunks)}

Requirements:
1. Import PaperCard component from './components/PaperCard.jsx'
2. Import data from './data.json'
3. Show paper metadata at top (title, authors)
4. Display sections in responsive grid (2 columns desktop, 1 mobile)
5. Use Tailwind CSS for styling
6. Clean, modern, academic design
7. NO external dependencies beyond React

Data structure (will be in data.json):
{{
  "paper": {{
    "title": "...",
    "authors": [...],
    "published": "..."
  }},
  "chunks": [
    {{
      "id": "chunk_0",
      "title": "Section Title",
      "summary": "Summary text...",
      "full_text": "Full section text...",
      "metadata": {{"key_terms": ["term1", "term2"]}}
    }}
  ]
}}

Example sections: {json.dumps(chunks_summary, indent=2)}

Generate ONLY the App.jsx code. No explanations.
The component should:
- Use useState from react
- Map over chunks from imported data
- Pass each chunk to PaperCard component
- Have responsive Tailwind classes

Code should start with: import {{ useState }} from 'react';
"""

        try:
            response = self.model.generate_content(prompt)
            code = response.text.strip()

            # Extract code from markdown if present
            code = self._extract_code(code)

            return code
        except Exception as e:
            logger.error(f"React generation failed: {e}")
            raise

    def _extract_code(self, text: str) -> str:
        """Extract code from markdown code blocks"""
        # Remove markdown code blocks
        if "```" in text:
            # Extract content between ``` markers
            pattern = r"```(?:jsx|javascript|js|tsx|react)?\n(.*?)```"
            matches = re.findall(pattern, text, re.DOTALL)
            if matches:
                return matches[0].strip()

        return text.strip()
