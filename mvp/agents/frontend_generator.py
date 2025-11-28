"""Frontend Generator Agent - Generates React components using Gemini 2.0 Flash"""
from typing import Dict, List
from pathlib import Path
from loguru import logger
import json
import shutil

from tools.gemini_client import GeminiClient
from config.settings import settings


class FrontendGeneratorAgent:
    """Generate React frontend using Gemini 2.0 Flash"""

    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or settings.frontend_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Use Gemini 2.0 Flash specifically for code generation
        self.gemini = GeminiClient(model=settings.frontend_model)

    def generate(self, paper_data: Dict, chunks: List[Dict]) -> Path:
        """
        Generate React application

        Args:
            paper_data: Original paper metadata
            chunks: Processed chunks

        Returns:
            Path to generated frontend directory
        """
        paper_id = paper_data["paper_id"]
        logger.info(f"Generating frontend for: {paper_data['title']}")

        frontend_dir = self.output_dir / paper_id
        frontend_dir.mkdir(exist_ok=True)

        # Create directory structure
        src_dir = frontend_dir / "src"
        src_dir.mkdir(exist_ok=True)
        components_dir = src_dir / "components"
        components_dir.mkdir(exist_ok=True)

        # Generate files
        self._generate_package_json(frontend_dir, paper_id)
        self._generate_index_html(frontend_dir, paper_data)
        self._generate_vite_config(frontend_dir)
        self._generate_tailwind_config(frontend_dir)
        self._generate_postcss_config(frontend_dir)
        self._generate_main_jsx(src_dir)
        self._generate_index_css(src_dir)
        self._generate_paper_card(components_dir)
        self._generate_app_component(src_dir, paper_data, chunks)
        self._generate_data_json(src_dir, paper_data, chunks)

        logger.success(f"Frontend generated: {frontend_dir}")
        return frontend_dir

    def _generate_app_component(self, src_dir: Path, paper_data: Dict, chunks: List[Dict]):
        """Generate main App.jsx using Gemini 2.0 Flash"""
        logger.info("Generating App.jsx with Gemini 2.0 Flash...")

        # Generate component using Gemini
        component_code = self.gemini.generate_react_component(
            paper_title=paper_data["title"],
            paper_authors=paper_data["authors"],
            chunks=chunks
        )

        # If generation failed or is invalid, use fallback
        if not component_code or "import" not in component_code:
            logger.warning("Gemini generation incomplete, using template")
            component_code = self._get_fallback_app()

        # Save App.jsx
        app_path = src_dir / "App.jsx"
        with open(app_path, "w", encoding="utf-8") as f:
            f.write(component_code)

        logger.info(f"Generated: {app_path}")

    def _get_fallback_app(self) -> str:
        """Fallback App component if Gemini fails"""
        return """import { useState } from 'react';
import PaperCard from './components/PaperCard';
import data from './data.json';

function App() {
  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            {data.paper.title}
          </h1>
          <div className="text-lg text-gray-600 mb-2">
            <span className="font-semibold">Authors:</span> {data.paper.authors.join(', ')}
          </div>
          <div className="text-sm text-gray-500">
            Published: {new Date(data.paper.published).toLocaleDateString()}
          </div>
          <a
            href={data.paper.arxiv_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            View on ArXiv →
          </a>
        </div>

        {/* Chunks Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {data.chunks.map((chunk) => (
            <PaperCard key={chunk.id} chunk={chunk} />
          ))}
        </div>
      </div>
    </div>
  );
}

export default App;
"""

    def _generate_paper_card(self, components_dir: Path):
        """Generate PaperCard component"""
        card_code = """import { useState } from 'react';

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
        card_path = components_dir / "PaperCard.jsx"
        with open(card_path, "w", encoding="utf-8") as f:
            f.write(card_code)

    def _generate_data_json(self, src_dir: Path, paper_data: Dict, chunks: List[Dict]):
        """Save chunks data as JSON"""
        data = {
            "paper": {
                "title": paper_data["title"],
                "authors": paper_data["authors"],
                "published": paper_data["published"],
                "arxiv_url": paper_data["arxiv_url"]
            },
            "chunks": chunks
        }

        data_path = src_dir / "data.json"
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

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
    <meta name="description" content="{paper_data['abstract'][:200] if paper_data.get('abstract') else ''}..." />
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

    def _generate_tailwind_config(self, frontend_dir: Path):
        """Generate tailwind.config.js"""
        config = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
"""
        with open(frontend_dir / "tailwind.config.js", "w") as f:
            f.write(config)

    def _generate_postcss_config(self, frontend_dir: Path):
        """Generate postcss.config.js"""
        config = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""
        with open(frontend_dir / "postcss.config.js", "w") as f:
            f.write(config)

    def _generate_main_jsx(self, src_dir: Path):
        """Generate main.jsx"""
        main = """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
"""
        with open(src_dir / "main.jsx", "w") as f:
            f.write(main)

    def _generate_index_css(self, src_dir: Path):
        """Generate index.css"""
        css = """@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
"""
        with open(src_dir / "index.css", "w") as f:
            f.write(css)
