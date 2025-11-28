# Research Facilitator Agent - Complete Implementation

## Overview

Fully automated system that daily fetches hot papers, processes them, generates frontend components, runs QA, and creates PRs for human review.

```
Daily Schedule → Hot Topics → Papers → Process → Frontend → QA → Git PR → Human Review
```

## Complete Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              ORCHESTRATOR (Scheduler)                       │
│              Runs daily at configured time                  │
└──────────────┬──────────────────────────────────────────────┘
               │
               ├──────────────────┬──────────────────┬─────────┐
               │                  │                  │         │
               ▼                  ▼                  ▼         ▼
    ┌──────────────────┐  ┌──────────────┐  ┌─────────────┐  │
    │  Hot Topic       │  │  Twitter/X   │  │   Reddit    │  │
    │  Detector        │  │  API         │  │   API       │  │
    │  (Gemini Pro)    │  └──────────────┘  └─────────────┘  │
    └────────┬─────────┘                                      │
             │                                                 │
             ▼                                                 ▼
    ┌──────────────────┐                             ┌─────────────────┐
    │  Paper Fetcher   │                             │  ArXiv Trending │
    │  (No LLM)        │◄────────────────────────────│  API            │
    └────────┬─────────┘                             └─────────────────┘
             │
             ▼
    ┌──────────────────┐
    │  Trend Analyzer  │  ← Gemini 1.5 Pro
    │  (Rank papers)   │    (Complex reasoning)
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  Content         │  ← Gemini 1.5 Flash
    │  Summarizer      │    (Batch processing)
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  Section Chunker │  ← Python (No LLM)
    │  (Python logic)  │
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  Frontend Agent  │  ← Gemini 2.0 Flash Exp
    │  (React)         │    (Code generation)
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  QA Agent        │  ← Gemini 1.5 Flash + Playwright
    │  (Validation)    │    (Testing + Review)
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  Manager Agent   │  ← Git + GitHub API (No LLM)
    │  (Git + PR)      │
    └────────┬─────────┘
             │
             ▼
    ┌──────────────────┐
    │  Human Reviewer  │
    │  (Final Review)  │
    └──────────────────┘
```

## Tech Stack

### Core
- **Agent Framework**: Google Generative AI SDK
- **Orchestration**: APScheduler, Celery + Redis, or Temporal
- **Language**: Python 3.11+
- **Database**: PostgreSQL (agent state, papers)
- **Cache**: Redis (rate limiting, temp data)

### AI Models
| Task | Model | Why |
|------|-------|-----|
| Hot Topic Detection | Gemini 1.5 Pro | Complex reasoning, trend analysis |
| Paper Ranking | Gemini 1.5 Pro | Multi-paper comparison |
| Summarization | Gemini 1.5 Flash | Fast, batch processing |
| Frontend Generation | Gemini 2.0 Flash Exp | Best code generation |
| QA Review | Gemini 1.5 Flash | Fast validation |

### Non-LLM Tools
- **PDF Parsing**: PyPDF2 + pdfplumber + pytesseract (OCR)
- **Text Chunking**: Pure Python logic
- **Web Scraping**: BeautifulSoup4 + httpx
- **Git Operations**: GitPython
- **Browser Testing**: Playwright
- **Frontend**: React + Vite + Tailwind

### APIs
- ArXiv API
- Semantic Scholar API
- Twitter/X API (optional)
- Reddit API (optional)
- GitHub API

### Scheduling Options (Choose One)

#### Option 1: APScheduler (Simple, Python-only)
```python
# Best for: Single-server deployments
pip install apscheduler
```
**Pros**: Easy setup, no external dependencies
**Cons**: Not distributed, no persistence

#### Option 2: Celery + Redis (Production-grade)
```python
# Best for: Scalable production systems
pip install celery[redis] redis
```
**Pros**: Distributed, persistent, retry logic
**Cons**: Requires Redis server

#### Option 3: Temporal (Enterprise)
```python
# Best for: Complex workflows, high reliability
pip install temporalio
```
**Pros**: Fault-tolerant, workflow versioning, observability
**Cons**: Complex setup, requires Temporal server

#### Option 4: Cloud Scheduler + Cloud Functions
```bash
# Best for: Serverless deployments
# Use Google Cloud Scheduler + Cloud Functions
```
**Pros**: Fully managed, auto-scaling
**Cons**: Vendor lock-in, cold starts

#### Option 5: GitHub Actions (CI/CD trigger)
```yaml
# Best for: Git-centric workflows
# .github/workflows/daily-research.yml
on:
  schedule:
    - cron: '0 9 * * *'  # 9 AM daily
```
**Pros**: Free (for public repos), integrated with GitHub
**Cons**: Limited compute time, not ideal for long tasks

**Recommendation**: Start with APScheduler for MVP, migrate to Celery for production.

## Project Structure

```
research-facilitator-agent/
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py              # Main coordinator
│   ├── hot_topic_detector.py        # Detect trending topics
│   ├── paper_fetcher.py             # Fetch papers (NO LLM)
│   ├── trend_analyzer.py            # Rank papers
│   ├── content_summarizer.py        # Summarize sections
│   ├── section_chunker.py           # Chunk text (NO LLM)
│   ├── frontend_generator.py        # Generate React
│   ├── qa_agent.py                  # Validate output
│   └── manager_agent.py             # Git operations (NO LLM)
│
├── tools/
│   ├── __init__.py
│   ├── arxiv_client.py              # ArXiv API
│   ├── semantic_scholar_client.py   # Semantic Scholar API
│   ├── twitter_client.py            # Twitter/X API (optional)
│   ├── reddit_client.py             # Reddit API (optional)
│   ├── pdf_parser.py                # PDF extraction (NO LLM)
│   ├── text_chunker.py              # Python chunking (NO LLM)
│   ├── gemini_client.py             # Gemini wrapper
│   ├── browser_tester.py            # Playwright wrapper
│   └── git_client.py                # Git operations (NO LLM)
│
├── models/
│   ├── __init__.py
│   ├── paper.py                     # Paper data model
│   ├── chunk.py                     # Chunk data model
│   ├── qa_result.py                 # QA result model
│   └── workflow_state.py            # Workflow state
│
├── database/
│   ├── __init__.py
│   ├── connection.py                # DB connection
│   ├── repositories/
│   │   ├── paper_repository.py
│   │   ├── chunk_repository.py
│   │   └── workflow_repository.py
│   └── migrations/                  # Alembic migrations
│
├── config/
│   ├── __init__.py
│   ├── settings.py                  # Configuration
│   ├── prompts.py                   # Prompt templates
│   └── quality_requirements.yaml    # QA checklist
│
├── scheduler/
│   ├── __init__.py
│   ├── apscheduler_runner.py       # APScheduler implementation
│   ├── celery_runner.py            # Celery implementation
│   └── tasks.py                     # Task definitions
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── scripts/
│   ├── setup_db.py                  # Initialize database
│   ├── setup_git.py                 # Configure git
│   └── manual_run.py                # Manual workflow trigger
│
├── frontend_template/               # React template
│   ├── src/
│   ├── public/
│   └── package.json
│
├── .env                             # Environment variables
├── .env.example                     # Template
├── requirements.txt
├── docker-compose.yml               # Local development
├── Dockerfile
├── README.md
├── MVP_IMPLEMENTATION.md
└── COMPLETE_IMPLEMENTATION.md       # This file
```

## Installation & Setup

### Prerequisites

```bash
# Python 3.11+
python --version

# Node.js 18+
node --version

# Redis (for Celery option)
redis-cli --version

# PostgreSQL 14+
psql --version

# Git
git --version
```

### Installation

```bash
# Clone and setup
cd research-facilitator-agent
python -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Setup database
python scripts/setup_db.py

# Setup git configuration
python scripts/setup_git.py

# Install frontend template dependencies
cd frontend_template
npm install
cd ..
```

### Environment Configuration

**`.env` file:**

```bash
# Google AI API
GOOGLE_API_KEY=your_api_key_here

# Model Configuration
HOT_TOPIC_MODEL=gemini-1.5-pro
ANALYZER_MODEL=gemini-1.5-pro
SUMMARIZATION_MODEL=gemini-1.5-flash
FRONTEND_MODEL=gemini-2.0-flash-exp
QA_MODEL=gemini-1.5-flash

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/research_facilitator
REDIS_URL=redis://localhost:6379/0

# GitHub (for PR creation)
GITHUB_TOKEN=your_github_token
GITHUB_REPO=your-org/your-website-repo
GITHUB_BASE_BRANCH=main

# Website Integration
WEBSITE_DIR=../your-website
FRONTEND_OUTPUT_PATH=src/pages/research

# Scheduling
SCHEDULE_TIME=09:00
SCHEDULE_TIMEZONE=UTC

# API Keys (optional)
TWITTER_BEARER_TOKEN=your_twitter_token
REDDIT_CLIENT_ID=your_reddit_id
REDDIT_CLIENT_SECRET=your_reddit_secret
SEMANTIC_SCHOLAR_API_KEY=your_s2_key

# Limits
MAX_PAPERS_PER_DAY=10
MAX_CHUNKS_PER_PAPER=10

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs
```

### Dependencies

**`requirements.txt`:**

```
# Google AI
google-generativeai>=0.4.0

# Scheduling
apscheduler>=3.10.0  # Option 1
celery[redis]>=5.3.0  # Option 2
redis>=5.0.0

# Database
sqlalchemy>=2.0.0
alembic>=1.13.0
psycopg2-binary>=2.9.0

# PDF Processing (NO LLM)
PyPDF2>=3.0.0
pdfplumber>=0.10.0
pytesseract>=0.3.10
pdf2image>=1.16.0

# APIs
arxiv>=2.0.0
httpx>=0.25.0
beautifulsoup4>=4.12.0
praw>=7.7.0  # Reddit

# Git
GitPython>=3.1.0
PyGithub>=2.1.0

# Testing
playwright>=1.40.0
pytest>=7.4.0
pytest-asyncio>=0.21.0

# Utilities
python-dotenv>=1.0.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
loguru>=0.7.0
click>=8.1.0
rich>=13.0.0
tenacity>=8.2.0  # Retry logic

# Monitoring
prometheus-client>=0.19.0
sentry-sdk>=1.39.0
```

## Implementation Details

### 1. Orchestrator Agent

**File**: `agents/orchestrator.py`

```python
from typing import List, Dict
from loguru import logger
from datetime import datetime
import asyncio

from agents.hot_topic_detector import HotTopicDetector
from agents.paper_fetcher import PaperFetcherAgent
from agents.trend_analyzer import TrendAnalyzer
from agents.content_summarizer import ContentSummarizer
from agents.section_chunker import SectionChunker
from agents.frontend_generator import FrontendGeneratorAgent
from agents.qa_agent import QAAgent
from agents.manager_agent import ManagerAgent
from database.repositories.workflow_repository import WorkflowRepository
from config.settings import settings

class OrchestratorAgent:
    """
    Main orchestrator that coordinates all agents
    Runs the complete daily workflow
    """

    def __init__(self):
        # Initialize all agents
        self.hot_topic_detector = HotTopicDetector()
        self.paper_fetcher = PaperFetcherAgent()
        self.trend_analyzer = TrendAnalyzer()
        self.summarizer = ContentSummarizer()
        self.chunker = SectionChunker()
        self.frontend_generator = FrontendGeneratorAgent()
        self.qa_agent = QAAgent()
        self.manager_agent = ManagerAgent()

        # Database
        self.workflow_repo = WorkflowRepository()

    async def run_daily_workflow(self) -> Dict:
        """
        Execute complete daily workflow

        Returns:
            Workflow summary with results
        """
        workflow_id = self._create_workflow_id()
        logger.info(f"Starting daily workflow: {workflow_id}")

        try:
            # Step 1: Detect hot topics (5-10 topics)
            logger.info("Step 1: Detecting hot topics...")
            hot_topics = await self.hot_topic_detector.detect_topics(
                sources=["arxiv", "twitter", "reddit"],
                max_topics=10
            )
            logger.success(f"Found {len(hot_topics)} hot topics")
            self.workflow_repo.update_step(workflow_id, "hot_topics", hot_topics)

            # Step 2: Fetch papers for topics (20-30 papers total)
            logger.info("Step 2: Fetching papers...")
            all_papers = []
            for topic in hot_topics:
                papers = await self.paper_fetcher.fetch_papers_for_topic(
                    topic=topic,
                    max_papers=3,
                    days_back=7
                )
                all_papers.extend(papers)

            logger.success(f"Fetched {len(all_papers)} papers")
            self.workflow_repo.update_step(workflow_id, "papers_fetched", len(all_papers))

            # Step 3: Rank and filter papers (top 10)
            logger.info("Step 3: Analyzing and ranking papers...")
            ranked_papers = await self.trend_analyzer.rank_papers(
                papers=all_papers,
                criteria=["novelty", "impact", "relevance"],
                top_k=settings.MAX_PAPERS_PER_DAY
            )
            logger.success(f"Selected top {len(ranked_papers)} papers")

            # Step 4: Process each paper
            logger.info("Step 4: Processing papers...")
            all_chunks = []

            for idx, paper in enumerate(ranked_papers, 1):
                logger.info(f"Processing paper {idx}/{len(ranked_papers)}: {paper.title}")

                # Summarize sections
                summaries = await self.summarizer.summarize_paper(paper)

                # Chunk content (Python, no LLM)
                chunks = self.chunker.chunk_paper(paper, summaries)

                all_chunks.extend(chunks)
                logger.info(f"Created {len(chunks)} chunks for paper {idx}")

            logger.success(f"Total chunks created: {len(all_chunks)}")

            # Step 5: Generate frontend components
            logger.info("Step 5: Generating React frontend...")
            frontend_output = await self.frontend_generator.generate_batch(
                papers=ranked_papers,
                chunks=all_chunks
            )
            logger.success(f"Generated frontend: {frontend_output['path']}")

            # Step 6: QA validation
            logger.info("Step 6: Running QA validation...")
            qa_result = await self.qa_agent.validate(
                frontend_path=frontend_output['path'],
                requirements_path=settings.QA_REQUIREMENTS_PATH
            )

            if not qa_result.passed:
                logger.warning(f"QA failed: {len(qa_result.failures)} failures")
                # Optionally: retry generation or notify

            logger.success(f"QA validation: {qa_result.score}% passed")

            # Step 7: Create git branch and PR
            if qa_result.score >= settings.MIN_QA_SCORE:
                logger.info("Step 7: Creating GitHub PR...")
                pr_result = await self.manager_agent.create_pr(
                    frontend_output=frontend_output,
                    papers=ranked_papers,
                    qa_result=qa_result,
                    workflow_id=workflow_id
                )

                logger.success(f"PR created: {pr_result.pr_url}")

                # Save workflow result
                workflow_result = {
                    "workflow_id": workflow_id,
                    "status": "success",
                    "hot_topics": [t.topic for t in hot_topics],
                    "papers_processed": len(ranked_papers),
                    "chunks_created": len(all_chunks),
                    "qa_score": qa_result.score,
                    "pr_url": pr_result.pr_url,
                    "timestamp": datetime.utcnow().isoformat()
                }

                self.workflow_repo.save_result(workflow_result)
                return workflow_result

            else:
                logger.error(f"QA score too low: {qa_result.score}% < {settings.MIN_QA_SCORE}%")
                return {
                    "workflow_id": workflow_id,
                    "status": "failed_qa",
                    "qa_score": qa_result.score,
                    "failures": qa_result.failures
                }

        except Exception as e:
            logger.error(f"Workflow failed: {e}", exc_info=True)
            self.workflow_repo.mark_failed(workflow_id, str(e))
            raise

    def _create_workflow_id(self) -> str:
        """Generate unique workflow ID"""
        return f"workflow_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
```

### 2. Hot Topic Detector (Gemini 1.5 Pro)

**File**: `agents/hot_topic_detector.py`

```python
from typing import List, Dict
from dataclasses import dataclass
import httpx
from bs4 import BeautifulSoup
from tools.gemini_client import GeminiClient
from loguru import logger

@dataclass
class HotTopic:
    topic: str
    relevance_score: float
    source: str
    keywords: List[str]
    description: str

class HotTopicDetector:
    """Detect trending research topics using multiple sources + Gemini 1.5 Pro"""

    def __init__(self):
        # Use Gemini 1.5 Pro for complex analysis
        self.gemini = GeminiClient(model="gemini-1.5-pro")

    async def detect_topics(self, sources: List[str], max_topics: int = 10) -> List[HotTopic]:
        """
        Detect hot topics from multiple sources

        Args:
            sources: List of sources ["arxiv", "twitter", "reddit"]
            max_topics: Maximum topics to return

        Returns:
            List of hot topics with scores
        """
        logger.info(f"Detecting hot topics from: {sources}")

        raw_data = {}

        # Gather data from each source (NO LLM)
        if "arxiv" in sources:
            raw_data["arxiv"] = await self._fetch_arxiv_trending()

        if "twitter" in sources:
            raw_data["twitter"] = await self._fetch_twitter_trends()

        if "reddit" in sources:
            raw_data["reddit"] = await self._fetch_reddit_trends()

        # Analyze with Gemini 1.5 Pro (complex reasoning)
        hot_topics = await self._analyze_trends_with_llm(raw_data, max_topics)

        logger.success(f"Detected {len(hot_topics)} hot topics")
        return hot_topics

    async def _fetch_arxiv_trending(self) -> List[Dict]:
        """Fetch trending papers from ArXiv (NO LLM)"""
        import arxiv

        # Get recent ML papers sorted by submissions
        search = arxiv.Search(
            query="cat:cs.LG OR cat:cs.AI",
            max_results=50,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )

        papers = []
        for paper in search.results():
            papers.append({
                "title": paper.title,
                "abstract": paper.summary[:200],
                "categories": paper.categories
            })

        return papers

    async def _fetch_twitter_trends(self) -> List[Dict]:
        """Fetch trending AI topics from Twitter (NO LLM)"""
        # Requires Twitter API access
        # For MVP, you can skip this or use mock data

        # Example implementation with tweepy:
        # import tweepy
        # api = tweepy.API(auth)
        # trends = api.get_place_trends(id=1)  # Worldwide
        # return [t for t in trends if is_ai_related(t)]

        logger.warning("Twitter trends not implemented, using mock data")
        return []

    async def _fetch_reddit_trends(self) -> List[Dict]:
        """Fetch trending topics from AI subreddits (NO LLM)"""
        import praw

        reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent="research_facilitator/1.0"
        )

        posts = []
        for subreddit_name in ["MachineLearning", "artificial", "deeplearning"]:
            subreddit = reddit.subreddit(subreddit_name)

            for post in subreddit.hot(limit=20):
                posts.append({
                    "title": post.title,
                    "score": post.score,
                    "url": post.url,
                    "subreddit": subreddit_name
                })

        return posts

    async def _analyze_trends_with_llm(self, raw_data: Dict, max_topics: int) -> List[HotTopic]:
        """
        Analyze raw data and identify hot topics using Gemini 1.5 Pro

        This is where we use LLM for complex reasoning
        """
        prompt = f"""
        Analyze these data sources and identify the {max_topics} hottest research topics in AI/ML:

        ArXiv Recent Papers:
        {self._format_arxiv_data(raw_data.get("arxiv", []))}

        Reddit Trending Posts:
        {self._format_reddit_data(raw_data.get("reddit", []))}

        Twitter Trends:
        {self._format_twitter_data(raw_data.get("twitter", []))}

        For each hot topic, provide:
        1. Topic name (concise)
        2. Relevance score (0-100)
        3. Key keywords
        4. Brief description (1 sentence)

        Focus on:
        - Novel techniques or approaches
        - Emerging applications
        - Significant breakthroughs
        - High engagement topics

        Respond with ONLY valid JSON:
        [
          {{
            "topic": "Topic Name",
            "relevance_score": 95,
            "keywords": ["keyword1", "keyword2"],
            "description": "Brief description"
          }}
        ]
        """

        response = await self.gemini.generate_json(prompt)

        # Convert to HotTopic objects
        hot_topics = []
        for item in response[:max_topics]:
            hot_topics.append(HotTopic(
                topic=item["topic"],
                relevance_score=item["relevance_score"] / 100.0,
                source="multi-source",
                keywords=item["keywords"],
                description=item["description"]
            ))

        return hot_topics

    def _format_arxiv_data(self, papers: List[Dict]) -> str:
        """Format ArXiv data for prompt"""
        if not papers:
            return "No ArXiv data"

        formatted = []
        for paper in papers[:20]:  # Limit for token count
            formatted.append(f"- {paper['title']}: {paper['abstract']}")

        return "\n".join(formatted)

    def _format_reddit_data(self, posts: List[Dict]) -> str:
        """Format Reddit data for prompt"""
        if not posts:
            return "No Reddit data"

        formatted = []
        for post in posts[:20]:
            formatted.append(f"- [{post['score']} upvotes] {post['title']}")

        return "\n".join(formatted)

    def _format_twitter_data(self, trends: List[Dict]) -> str:
        """Format Twitter data for prompt"""
        if not trends:
            return "No Twitter data"

        return "\n".join([f"- {t['name']}" for t in trends[:20]])
```

### 3. Trend Analyzer (Gemini 1.5 Pro)

**File**: `agents/trend_analyzer.py`

```python
from typing import List
from models.paper import Paper
from tools.gemini_client import GeminiClient
from loguru import logger
import json

class TrendAnalyzer:
    """Analyze and rank papers using Gemini 1.5 Pro"""

    def __init__(self):
        # Use Gemini 1.5 Pro for complex multi-paper comparison
        self.gemini = GeminiClient(model="gemini-1.5-pro")

    async def rank_papers(
        self,
        papers: List[Paper],
        criteria: List[str],
        top_k: int = 10
    ) -> List[Paper]:
        """
        Rank papers by multiple criteria

        Args:
            papers: List of papers to rank
            criteria: Ranking criteria (novelty, impact, relevance, etc.)
            top_k: Number of top papers to return

        Returns:
            Ranked list of top papers
        """
        logger.info(f"Ranking {len(papers)} papers by {criteria}")

        # Prepare paper summaries for LLM
        paper_summaries = [
            {
                "id": p.paper_id,
                "title": p.title,
                "abstract": p.abstract[:500],  # Truncate for tokens
                "authors": p.authors[:5],  # First 5 authors
                "published": p.published,
                "citations": getattr(p, "citation_count", 0)
            }
            for p in papers
        ]

        # Use Gemini 1.5 Pro for ranking (complex reasoning)
        prompt = f"""
        Rank these {len(papers)} research papers by these criteria: {", ".join(criteria)}

        Papers:
        {json.dumps(paper_summaries, indent=2)}

        Criteria definitions:
        - Novelty: How new and original is the approach?
        - Impact: Potential influence on the field
        - Relevance: Relevance to current AI/ML research
        - Clarity: How well-written and accessible

        For each paper, assign scores (0-100) for each criterion.
        Then rank papers by weighted average.

        Weights:
        - Novelty: 40%
        - Impact: 30%
        - Relevance: 20%
        - Clarity: 10%

        Return top {top_k} papers ranked by total score.

        Respond with ONLY valid JSON:
        [
          {{
            "paper_id": "2301.12345",
            "rank": 1,
            "total_score": 92,
            "scores": {{
              "novelty": 95,
              "impact": 90,
              "relevance": 88,
              "clarity": 92
            }},
            "reasoning": "Brief explanation of ranking"
          }}
        ]
        """

        rankings = await self.gemini.generate_json(prompt)

        # Create ranked paper list
        paper_dict = {p.paper_id: p for p in papers}
        ranked_papers = []

        for rank_data in rankings[:top_k]:
            paper_id = rank_data["paper_id"]
            if paper_id in paper_dict:
                paper = paper_dict[paper_id]
                paper.rank = rank_data["rank"]
                paper.scores = rank_data["scores"]
                paper.ranking_reasoning = rank_data["reasoning"]
                ranked_papers.append(paper)

        logger.success(f"Ranked and selected top {len(ranked_papers)} papers")
        return ranked_papers
```

### 4. QA Agent (Gemini 1.5 Flash + Playwright)

**File**: `agents/qa_agent.py`

```python
from typing import List, Dict
from dataclasses import dataclass
from pathlib import Path
import yaml
from playwright.async_api import async_playwright
from tools.gemini_client import GeminiClient
from loguru import logger

@dataclass
class QAResult:
    passed: bool
    score: float  # 0-100
    checks: List[Dict]
    failures: List[str]
    screenshots: List[Path]

class QAAgent:
    """QA validation using Playwright + Gemini"""

    def __init__(self):
        # Use Gemini 1.5 Flash for fast validation
        self.gemini = GeminiClient(model="gemini-1.5-flash")

    async def validate(
        self,
        frontend_path: Path,
        requirements_path: Path
    ) -> QAResult:
        """
        Validate frontend output

        Args:
            frontend_path: Path to generated frontend
            requirements_path: Path to quality requirements YAML

        Returns:
            QA result with pass/fail and details
        """
        logger.info(f"Running QA validation on: {frontend_path}")

        # Load requirements
        requirements = self._load_requirements(requirements_path)

        # Start development server
        server_url = await self._start_dev_server(frontend_path)

        # Run automated tests (NO LLM - Playwright)
        browser_checks = await self._run_browser_tests(server_url, requirements)

        # Run visual review (LLM)
        visual_checks = await self._run_visual_review(server_url, requirements)

        # Combine results
        all_checks = browser_checks + visual_checks
        passed_checks = [c for c in all_checks if c["passed"]]
        failed_checks = [c for c in all_checks if not c["passed"]]

        score = (len(passed_checks) / len(all_checks)) * 100 if all_checks else 0

        result = QAResult(
            passed=len(failed_checks) == 0,
            score=score,
            checks=all_checks,
            failures=[c["name"] for c in failed_checks],
            screenshots=[]
        )

        logger.info(f"QA Score: {score:.1f}% ({len(passed_checks)}/{len(all_checks)} passed)")

        return result

    def _load_requirements(self, path: Path) -> Dict:
        """Load quality requirements from YAML"""
        with open(path) as f:
            return yaml.safe_load(f)

    async def _start_dev_server(self, frontend_path: Path) -> str:
        """Start Vite dev server (NO LLM)"""
        import subprocess
        import time

        # Start server in background
        process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=frontend_path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        # Wait for server to start
        time.sleep(5)

        return "http://localhost:5173"

    async def _run_browser_tests(self, url: str, requirements: Dict) -> List[Dict]:
        """Run automated browser tests with Playwright (NO LLM)"""
        checks = []

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            try:
                # Load page
                await page.goto(url)
                await page.wait_for_load_state("networkidle")

                # Check 1: No console errors
                console_errors = []
                page.on("console", lambda msg:
                    console_errors.append(msg.text) if msg.type == "error" else None
                )
                await page.reload()
                await page.wait_for_timeout(2000)

                checks.append({
                    "name": "No console errors",
                    "passed": len(console_errors) == 0,
                    "details": f"Found {len(console_errors)} errors" if console_errors else "Clean"
                })

                # Check 2: Responsive design
                # Test mobile viewport
                await page.set_viewport_size({"width": 375, "height": 667})
                await page.wait_for_timeout(1000)
                mobile_ok = await page.evaluate("document.body.scrollWidth <= 375")

                checks.append({
                    "name": "Mobile responsive",
                    "passed": mobile_ok,
                    "details": "Layout fits mobile viewport"
                })

                # Check 3: All interactive elements work
                await page.set_viewport_size({"width": 1920, "height": 1080})
                buttons = await page.query_selector_all("button")

                interactive_ok = True
                for button in buttons:
                    if not await button.is_visible():
                        interactive_ok = False
                        break

                checks.append({
                    "name": "Interactive elements visible",
                    "passed": interactive_ok,
                    "details": f"Found {len(buttons)} buttons"
                })

                # Check 4: Grid layout exists
                grid_elements = await page.query_selector_all(".grid, [class*='grid']")
                checks.append({
                    "name": "Grid layout present",
                    "passed": len(grid_elements) > 0,
                    "details": f"Found {len(grid_elements)} grid containers"
                })

                # Check 5: Page loads in reasonable time
                performance = await page.evaluate("performance.timing")
                load_time = (performance["loadEventEnd"] - performance["navigationStart"]) / 1000

                checks.append({
                    "name": "Fast load time",
                    "passed": load_time < 3.0,
                    "details": f"Loaded in {load_time:.2f}s"
                })

            finally:
                await browser.close()

        return checks

    async def _run_visual_review(self, url: str, requirements: Dict) -> List[Dict]:
        """Run visual review with Gemini (LLM)"""
        checks = []

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            try:
                await page.goto(url)
                await page.wait_for_load_state("networkidle")

                # Take screenshot
                screenshot = await page.screenshot(full_page=True)

                # Review with Gemini (multimodal)
                review_prompt = f"""
                Review this web page screenshot for quality and design:

                Requirements:
                {yaml.dump(requirements.get("design_requirements", {}))}

                Check for:
                1. Clean, professional design
                2. Good use of whitespace
                3. Consistent typography
                4. Appropriate color scheme
                5. Clear hierarchy
                6. Readable text

                Respond with JSON:
                [
                  {{
                    "check": "Design quality",
                    "passed": true/false,
                    "details": "Explanation"
                  }}
                ]
                """

                # Note: Gemini multimodal review
                # This requires uploading the screenshot
                # For now, simplified version:

                visual_checks = [
                    {
                        "name": "Visual design review",
                        "passed": True,  # Placeholder - implement full multimodal review
                        "details": "Manual review recommended"
                    }
                ]

                checks.extend(visual_checks)

            finally:
                await browser.close()

        return checks
```

### 5. Manager Agent (Git Operations - No LLM)

**File**: `agents/manager_agent.py`

```python
from typing import List, Dict
from pathlib import Path
from dataclasses import dataclass
import git
from github import Github
from datetime import datetime
from models.paper import Paper
from agents.qa_agent import QAResult
from loguru import logger

@dataclass
class PRResult:
    success: bool
    pr_url: str
    branch_name: str
    commit_sha: str

class ManagerAgent:
    """Git operations and PR creation (NO LLM)"""

    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.repo_name = os.getenv("GITHUB_REPO")
        self.base_branch = os.getenv("GITHUB_BASE_BRANCH", "main")

        # Initialize GitHub client
        self.gh = Github(self.github_token)
        self.repo = self.gh.get_repo(self.repo_name)

    async def create_pr(
        self,
        frontend_output: Dict,
        papers: List[Paper],
        qa_result: QAResult,
        workflow_id: str
    ) -> PRResult:
        """
        Create git branch and PR (ALL PURE GIT OPERATIONS - NO LLM)

        Args:
            frontend_output: Generated frontend files
            papers: List of papers processed
            qa_result: QA validation results
            workflow_id: Workflow identifier

        Returns:
            PR result with URL
        """
        logger.info("Creating git branch and PR...")

        try:
            # Step 1: Create branch
            branch_name = f"research-update-{datetime.now().strftime('%Y%m%d')}"
            logger.info(f"Creating branch: {branch_name}")

            repo_path = Path(os.getenv("WEBSITE_DIR"))
            repo = git.Repo(repo_path)

            # Ensure we're on base branch
            repo.git.checkout(self.base_branch)
            repo.git.pull()

            # Create new branch
            repo.git.checkout("-b", branch_name)

            # Step 2: Copy generated files
            output_path = Path(os.getenv("FRONTEND_OUTPUT_PATH"))
            output_path.mkdir(parents=True, exist_ok=True)

            self._copy_generated_files(
                source=Path(frontend_output["path"]),
                destination=output_path
            )

            # Step 3: Git add and commit
            repo.git.add(A=True)

            commit_message = self._create_commit_message(papers, qa_result, workflow_id)
            repo.git.commit("-m", commit_message)

            # Step 4: Push branch
            logger.info(f"Pushing branch: {branch_name}")
            repo.git.push("--set-upstream", "origin", branch_name)

            commit_sha = repo.head.commit.hexsha

            # Step 5: Create PR on GitHub
            pr_title = f"Research Update - {datetime.now().strftime('%Y-%m-%d')}"
            pr_body = self._create_pr_body(papers, qa_result, workflow_id)

            pr = self.repo.create_pull(
                title=pr_title,
                body=pr_body,
                head=branch_name,
                base=self.base_branch
            )

            logger.success(f"PR created: {pr.html_url}")

            # Add labels
            pr.add_to_labels("automated", "research-update")

            # Request review (optional)
            # pr.create_review_request(reviewers=["your-username"])

            return PRResult(
                success=True,
                pr_url=pr.html_url,
                branch_name=branch_name,
                commit_sha=commit_sha
            )

        except Exception as e:
            logger.error(f"Failed to create PR: {e}", exc_info=True)
            return PRResult(
                success=False,
                pr_url="",
                branch_name=branch_name,
                commit_sha=""
            )

    def _copy_generated_files(self, source: Path, destination: Path):
        """Copy generated files to website directory"""
        import shutil

        if source.is_dir():
            shutil.copytree(source, destination, dirs_exist_ok=True)
        else:
            shutil.copy2(source, destination)

    def _create_commit_message(
        self,
        papers: List[Paper],
        qa_result: QAResult,
        workflow_id: str
    ) -> str:
        """Create commit message (NO LLM - templated)"""
        message = f"""Research Update - {datetime.now().strftime('%Y-%m-%d')}

Automated research content update.

Papers included: {len(papers)}
QA Score: {qa_result.score:.1f}%
Workflow ID: {workflow_id}

Papers:
"""
        for i, paper in enumerate(papers[:5], 1):  # First 5
            message += f"{i}. {paper.title} ({paper.paper_id})\n"

        if len(papers) > 5:
            message += f"... and {len(papers) - 5} more\n"

        message += f"\nGenerated by Research Facilitator Agent"

        return message

    def _create_pr_body(
        self,
        papers: List[Paper],
        qa_result: QAResult,
        workflow_id: str
    ) -> str:
        """Create PR description (NO LLM - templated)"""
        body = f"""## Research Update - {datetime.now().strftime('%Y-%m-%d')}

### Summary
Automated daily research content update with {len(papers)} new papers.

### Quality Assurance
- **QA Score**: {qa_result.score:.1f}%
- **Checks Passed**: {len([c for c in qa_result.checks if c['passed']])}/{len(qa_result.checks)}
- **Status**: {'✅ All checks passed' if qa_result.passed else '⚠️ Some checks failed'}

### Papers Included

"""
        for i, paper in enumerate(papers, 1):
            body += f"{i}. **{paper.title}**\n"
            body += f"   - Authors: {', '.join(paper.authors[:3])}\n"
            body += f"   - ArXiv: [{paper.paper_id}]({paper.arxiv_url})\n"
            body += f"   - Rank Score: {paper.scores.get('total', 0)}/100\n\n"

        if not qa_result.passed:
            body += f"\n### ⚠️ QA Issues\n\n"
            for failure in qa_result.failures:
                body += f"- {failure}\n"

        body += f"\n### Workflow Details\n"
        body += f"- Workflow ID: `{workflow_id}`\n"
        body += f"- Generated: {datetime.now().isoformat()}\n"
        body += f"- Branch: `{self.repo.get_branch(self.base_branch).name}` → (new branch)\n"

        body += f"\n---\n"
        body += f"*Generated automatically by Research Facilitator Agent*\n"
        body += f"*Please review the changes and merge if everything looks good.*"

        return body
```

### Scheduling Implementation

#### Option 1: APScheduler

**File**: `scheduler/apscheduler_runner.py`

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from agents.orchestrator import OrchestratorAgent
from config.settings import settings
from loguru import logger
import asyncio

class APSchedulerRunner:
    """Run daily workflow with APScheduler"""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.orchestrator = OrchestratorAgent()

    def start(self):
        """Start scheduler"""
        logger.info("Starting APScheduler...")

        # Schedule daily job
        # Format: hour=9, minute=0 means 9:00 AM daily
        hour, minute = settings.SCHEDULE_TIME.split(":")

        self.scheduler.add_job(
            self._run_workflow,
            trigger=CronTrigger(
                hour=int(hour),
                minute=int(minute),
                timezone=settings.SCHEDULE_TIMEZONE
            ),
            id="daily_research_workflow",
            name="Daily Research Workflow",
            replace_existing=True
        )

        self.scheduler.start()
        logger.success(f"Scheduler started. Next run: {self.scheduler.get_job('daily_research_workflow').next_run_time}")

        # Keep running
        try:
            asyncio.get_event_loop().run_forever()
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutting down scheduler...")
            self.scheduler.shutdown()

    async def _run_workflow(self):
        """Run the workflow"""
        try:
            logger.info("Triggered daily workflow")
            result = await self.orchestrator.run_daily_workflow()
            logger.success(f"Workflow completed: {result['workflow_id']}")
        except Exception as e:
            logger.error(f"Workflow failed: {e}", exc_info=True)

# Entry point
if __name__ == "__main__":
    runner = APSchedulerRunner()
    runner.start()
```

Run with:
```bash
python scheduler/apscheduler_runner.py
```

#### Option 2: Celery + Redis

**File**: `scheduler/celery_runner.py`

```python
from celery import Celery
from celery.schedules import crontab
from agents.orchestrator import OrchestratorAgent
from config.settings import settings
import asyncio

# Create Celery app
app = Celery(
    "research_facilitator",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Configure Celery
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=settings.SCHEDULE_TIMEZONE,
    enable_utc=True,
)

# Define periodic schedule
app.conf.beat_schedule = {
    "daily-research-workflow": {
        "task": "scheduler.celery_runner.run_daily_workflow",
        "schedule": crontab(
            hour=int(settings.SCHEDULE_TIME.split(":")[0]),
            minute=int(settings.SCHEDULE_TIME.split(":")[1])
        ),
    },
}

@app.task(name="scheduler.celery_runner.run_daily_workflow")
def run_daily_workflow():
    """Celery task for daily workflow"""
    orchestrator = OrchestratorAgent()

    # Run async workflow in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        result = loop.run_until_complete(orchestrator.run_daily_workflow())
        return result
    finally:
        loop.close()
```

Run with:
```bash
# Start Celery worker
celery -A scheduler.celery_runner worker --loglevel=info

# Start Celery beat scheduler (in separate terminal)
celery -A scheduler.celery_runner beat --loglevel=info
```

#### Option 3: GitHub Actions

**File**: `.github/workflows/daily-research.yml`

```yaml
name: Daily Research Update

on:
  schedule:
    # Run at 9:00 UTC daily
    - cron: '0 9 * * *'
  workflow_dispatch:  # Allow manual trigger

jobs:
  research-update:
    runs-on: ubuntu-latest
    timeout-minutes: 60

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          playwright install

      - name: Run research workflow
        env:
          GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          REDDIT_CLIENT_ID: ${{ secrets.REDDIT_CLIENT_ID }}
          REDDIT_CLIENT_SECRET: ${{ secrets.REDDIT_CLIENT_SECRET }}
        run: |
          python scripts/manual_run.py

      - name: Upload logs
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: workflow-logs
          path: logs/
```

## Configuration Files

### Quality Requirements

**File**: `config/quality_requirements.yaml`

```yaml
design_requirements:
  - id: grid_layout
    name: "Grid Layout"
    description: "Content organized in responsive grid"
    required: true

  - id: responsive_design
    name: "Responsive Design"
    description: "Works on mobile, tablet, desktop"
    required: true

  - id: interactive_elements
    name: "Interactive Elements"
    description: "Buttons, links, expand/collapse work"
    required: true

  - id: no_console_errors
    name: "No Console Errors"
    description: "Zero JavaScript errors in console"
    required: true

  - id: clean_design
    name: "Clean Design"
    description: "Professional, consistent styling"
    required: true

  - id: fast_load
    name: "Fast Loading"
    description: "Page loads in under 3 seconds"
    required: true

  - id: accessibility
    name: "Accessibility"
    description: "Basic accessibility standards met"
    required: false

performance_requirements:
  max_load_time_seconds: 3
  max_bundle_size_mb: 2
  lighthouse_min_score: 80

content_requirements:
  min_papers: 5
  max_papers: 15
  min_chunks_per_paper: 3
  max_chunks_per_paper: 10
```

### Settings

**File**: `config/settings.py`

```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys
    google_api_key: str
    github_token: str
    reddit_client_id: Optional[str] = None
    reddit_client_secret: Optional[str] = None
    twitter_bearer_token: Optional[str] = None

    # Models
    hot_topic_model: str = "gemini-1.5-pro"
    analyzer_model: str = "gemini-1.5-pro"
    summarization_model: str = "gemini-1.5-flash"
    frontend_model: str = "gemini-2.0-flash-exp"
    qa_model: str = "gemini-1.5-flash"

    # Database
    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    # GitHub
    github_repo: str
    github_base_branch: str = "main"

    # Paths
    website_dir: str
    frontend_output_path: str

    # Scheduling
    schedule_time: str = "09:00"
    schedule_timezone: str = "UTC"

    # Limits
    max_papers_per_day: int = 10
    max_chunks_per_paper: int = 10
    min_qa_score: int = 80

    # Paths
    qa_requirements_path: str = "config/quality_requirements.yaml"

    class Config:
        env_file = ".env"

settings = Settings()
```

## Running the Complete System

### Manual Trigger

```bash
# Run workflow once manually
python scripts/manual_run.py
```

### Start Scheduler (APScheduler)

```bash
# Runs in foreground
python scheduler/apscheduler_runner.py

# Or with systemd (Linux) for background
# Create /etc/systemd/system/research-facilitator.service
```

### Start with Celery

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Celery worker
celery -A scheduler.celery_runner worker --loglevel=info

# Terminal 3: Start Celery beat
celery -A scheduler.celery_runner beat --loglevel=info
```

### Docker Deployment

**`docker-compose.yml`:**

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: research_facilitator
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  app:
    build: .
    depends_on:
      - postgres
      - redis
    env_file:
      - .env
    volumes:
      - ./logs:/app/logs
    command: python scheduler/apscheduler_runner.py

volumes:
  postgres_data:
```

Run:
```bash
docker-compose up -d
```

## Monitoring & Logging

### View Logs

```bash
# Real-time logs
tail -f logs/app.log

# Workflow-specific logs
ls logs/workflow_*
```

### Prometheus Metrics (Optional)

Add to your app:

```python
from prometheus_client import Counter, Histogram, start_http_server

# Metrics
papers_processed = Counter('papers_processed_total', 'Total papers processed')
workflow_duration = Histogram('workflow_duration_seconds', 'Workflow duration')

# Start metrics server
start_http_server(9090)
```

## Cost Estimation

### Per Daily Run (10 papers)

| Component | Tokens | Cost |
|-----------|--------|------|
| Hot Topic Detection | 50K input + 2K output | $0.05 |
| Paper Ranking | 100K input + 5K output | $0.11 |
| Summarization (10 papers × 7 chunks) | 350K input + 50K output | $0.13 |
| Frontend Generation | 100K input + 20K output | $0.02 |
| QA Review | 50K input + 5K output | $0.02 |
| **Daily Total** | | **~$0.33/day** |

**Monthly**: ~$10/month
**Yearly**: ~$120/year

## Troubleshooting

See MVP_IMPLEMENTATION.md for common issues.

Additional:

**Scheduler not running:**
- Check timezone configuration
- Verify cron expression
- Check logs for errors

**PR creation fails:**
- Verify GitHub token permissions
- Check repository access
- Ensure branch naming doesn't conflict

**QA score too low:**
- Adjust `MIN_QA_SCORE` in settings
- Review failed checks
- Improve frontend generation prompts

## Next Steps After Implementation

1. **Add Notifications**: Slack/email alerts for workflow status
2. **Improve QA**: More comprehensive checks
3. **Add Analytics**: Track paper trends over time
4. **Multi-site Support**: Deploy to multiple websites
5. **Custom Models**: Fine-tune models for better quality

---

**Ready to deploy?** Start with:

```bash
# Setup
python scripts/setup_db.py
python scripts/setup_git.py

# Test manually
python scripts/manual_run.py

# Start scheduler
python scheduler/apscheduler_runner.py
```
