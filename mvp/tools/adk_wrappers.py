import json
import os
from pathlib import Path
from typing import Dict, List, Any
from agents.paper_fetcher import PaperFetcherAgent
from tools.text_chunker import TextChunker
from google import genai
from loguru import logger

# Initialize simple clients for tools (we can't pass the agent's client easily into tools unless we restructure, 
# so we'll instantiate lightweight helpers or reuse existing classes)

def fetch_and_parse_paper(paper_url: str) -> Dict[str, Any]:
    """
    Fetches a paper from ArXiv and extracts its text and metadata.

    Args:
        paper_url: The URL or ID of the ArXiv paper (e.g., "2301.12345").

    Returns:
        A dictionary containing paper metadata (title, authors, date) and 'full_text'.
    """
    # Reuse the existing logic which is robust
    fetcher = PaperFetcherAgent(output_dir=Path("mvp/output/papers"))
    return fetcher.fetch(paper_url)


def analyze_paper(paper_id: str) -> List[Dict[str, Any]]:
    """
    Reads paper text from file, chunks it, and summarizes each chunk.
    
    Args:
        paper_id: The ID of the paper to analyze.
        
    Returns:
        A list of processed chunks with summaries and key terms.
    """
    # Read text from the saved JSON file
    json_path = Path("mvp/output/papers") / f"{paper_id}.json"
    if not json_path.exists():
        raise FileNotFoundError(f"Paper data not found for {paper_id}. Please fetch it first.")
        
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        text = data.get("full_text", "")

    logger.info(f"Analyzing paper {paper_id}...")
    chunker = TextChunker()
    text_chunks = chunker.chunk(text, max_words=800, overlap=50)
    
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    processed_chunks = []
    
    for idx, chunk_text in enumerate(text_chunks):
        chunk_id = f"chunk_{idx}"
        title = f"Part {idx + 1}"
        
        # Summarize
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Summarize this text in under 100 words, focusing on key findings:\n\n{chunk_text}"
            )
            summary = response.text.strip()
        except Exception as e:
            logger.error(f"Summarization failed for {chunk_id}: {e}")
            summary = "Summary unavailable."

        # Extract Key Terms
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Extract 3-5 key technical terms from this text. Return ONLY a JSON array of strings (e.g. ['term1', 'term2']).\n\n{chunk_text}"
            )
            text_resp = response.text.strip()
            if text_resp.startswith("```json"):
                text_resp = text_resp[7:]
            if text_resp.startswith("```"):
                text_resp = text_resp[3:]
            if text_resp.endswith("```"):
                text_resp = text_resp[:-3]
            key_terms = json.loads(text_resp.strip())
        except Exception as e:
            logger.error(f"Key term extraction failed for {chunk_id}: {e}")
            key_terms = []

        processed_chunks.append({
            "id": chunk_id,
            "title": title,
            "section": f"part_{idx}",
            "summary": summary,
            "full_text": chunk_text,
            "metadata": {
                "key_terms": key_terms,
                "word_count": len(chunk_text.split())
            }
        })
        logger.info(f"Processed chunk {idx+1}/{len(text_chunks)}")

    return processed_chunks


def save_processed_data(paper_id: str, chunks: Any) -> str:
    """
    Saves the processed paper data (chunks with summaries) to a file.

    Args:
        paper_id: The ID of the paper.
        chunks: The list of processed chunks.

    Returns:
        The file path where data was saved.
    """
    output_dir = Path("mvp/output/processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = output_dir / f"{paper_id}_chunks.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"paper_id": paper_id, "chunks": chunks}, f, indent=2)
        
    return str(output_path)


def save_frontend_code(paper_id: str, app_code: str, components: Any) -> str:
    """
    Saves the generated React frontend code to files and scaffolds the project.

    Args:
        paper_id: The ID of the paper.
        app_code: The content of App.jsx.
        components: A dictionary of component filenames and their code.

    Returns:
        The directory path where the frontend was saved.
    """
    base_dir = Path(f"mvp/output/frontend/{paper_id}")
    src_dir = base_dir / "src"
    components_dir = src_dir / "components"
    
    # Create directory structure
    components_dir.mkdir(parents=True, exist_ok=True)
    
    # --- Scaffolding Files ---
    
    # 1. package.json
    if not (base_dir / "package.json").exists():
        pkg = {
            "name": f"paper-{paper_id}",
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
                "react-dom": "^18.2.0",
                "lucide-react": "^0.300.0"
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
        with open(base_dir / "package.json", "w") as f:
            json.dump(pkg, f, indent=2)

    # 2. vite.config.js
    if not (base_dir / "vite.config.js").exists():
        with open(base_dir / "vite.config.js", "w") as f:
            f.write("import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\n\nexport default defineConfig({\n  plugins: [react()],\n})")

    # 3. index.html
    if not (base_dir / "index.html").exists():
        html = f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Paper {paper_id}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>"""
        with open(base_dir / "index.html", "w") as f:
            f.write(html)

    # 4. src/main.jsx
    if not (src_dir / "main.jsx").exists():
        main_jsx = """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)"""
        with open(src_dir / "main.jsx", "w") as f:
            f.write(main_jsx)

    # 5. src/index.css
    if not (src_dir / "index.css").exists():
        with open(src_dir / "index.css", "w") as f:
            f.write("@tailwind base;\n@tailwind components;\n@tailwind utilities;")

    # 6. tailwind.config.js
    if not (base_dir / "tailwind.config.js").exists():
        tailwind_cfg = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}"""
        with open(base_dir / "tailwind.config.js", "w") as f:
            f.write(tailwind_cfg)

    # 7. postcss.config.js
    if not (base_dir / "postcss.config.js").exists():
        postcss_cfg = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}"""
        with open(base_dir / "postcss.config.js", "w") as f:
            f.write(postcss_cfg)

    # --- Agent Generated Code ---
    
    # Save App.jsx
    with open(src_dir / "App.jsx", "w", encoding="utf-8") as f:
        f.write(app_code)
        
    # Save components
    for filename, code in components.items():
        with open(components_dir / filename, "w", encoding="utf-8") as f:
            f.write(code)
            
    return str(base_dir)
