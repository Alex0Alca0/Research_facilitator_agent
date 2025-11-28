"""ArXiv Client - Wrapper for ArXiv API"""
import arxiv
from typing import Dict, Optional
from loguru import logger
import requests
import urllib3
import ssl

# --- SSL BYPASS CONFIGURATION ---
# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Monkeypatch requests to ignore SSL verification globally for this module usage
_old_request = requests.Session.request

def _new_request(self, method, url, *args, **kwargs):
    kwargs['verify'] = False
    return _old_request(self, method, url, *args, **kwargs)

requests.Session.request = _new_request

# Monkeypatch ssl for urllib (used by paper.download_pdf)
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    # Legacy Python that doesn't verify HTTPS certificates by default
    pass
else:
    # Handle target environment that doesn't support HTTPS verification
    ssl._create_default_https_context = _create_unverified_https_context
# --------------------------------

class ArXivClient:
    """Client for ArXiv API"""

    def fetch_paper(self, paper_id: str) -> Dict:
        """
        Fetch paper metadata from ArXiv

        Args:
            paper_id: ArXiv paper ID (e.g., "2301.12345")

        Returns:
            Paper metadata dictionary
        """
        logger.info(f"Fetching paper from ArXiv: {paper_id}")

        try:
            # Search ArXiv
            search = arxiv.Search(id_list=[paper_id])
            paper = next(search.results())

            # Extract metadata
            metadata = {
                "paper_id": paper_id,
                "title": paper.title,
                "authors": [author.name for author in paper.authors],
                "abstract": paper.summary,
                "published": paper.published.isoformat(),
                "updated": paper.updated.isoformat() if paper.updated else None,
                "pdf_url": paper.pdf_url,
                "arxiv_url": paper.entry_id,
                "categories": paper.categories,
                "primary_category": paper.primary_category,
                "comment": paper.comment,
                "journal_ref": paper.journal_ref,
                "doi": paper.doi
            }

            logger.success(f"Fetched: {paper.title}")
            return metadata

        except StopIteration:
            logger.error(f"Paper not found: {paper_id}")
            raise ValueError(f"Paper not found on ArXiv: {paper_id}")
        except Exception as e:
            logger.error(f"Failed to fetch paper: {e}")
            raise

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """
        Download PDF for paper

        Args:
            paper_id: ArXiv paper ID
            save_path: Path to save PDF

        Returns:
            Path to downloaded PDF
        """
        logger.info(f"Downloading PDF: {paper_id}")

        try:
            search = arxiv.Search(id_list=[paper_id])
            paper = next(search.results())

            # Download PDF
            paper.download_pdf(filename=save_path)

            logger.success(f"Downloaded: {save_path}")
            return save_path

        except Exception as e:
            logger.error(f"Failed to download PDF: {e}")
            raise

    @staticmethod
    def extract_paper_id(url_or_id: str) -> str:
        """
        Extract paper ID from ArXiv URL or return ID

        Args:
            url_or_id: ArXiv URL or paper ID

        Returns:
            Clean paper ID
        """
        # Handle various URL formats
        if "arxiv.org/abs/" in url_or_id:
            paper_id = url_or_id.split("/abs/")[-1]
        elif "arxiv.org/pdf/" in url_or_id:
            paper_id = url_or_id.split("/pdf/")[-1].replace(".pdf", "")
        else:
            paper_id = url_or_id

        # Remove version suffix (e.g., v1, v2)
        paper_id = paper_id.split("v")[0]

        return paper_id
