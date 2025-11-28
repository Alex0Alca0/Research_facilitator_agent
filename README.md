# Research Facilitator Agent

Automated system that daily fetches hot research papers, processes them, generates React frontend components, runs QA validation, and creates pull requests for human review.

## Overview

This project implements an agentic system using **Google Generative AI (Gemini models)** to automate research paper curation and frontend generation.

```
Daily Schedule → Hot Topics → Papers → Summarize → React Components → QA → Git PR
```

## Quick Start

### MVP (Minimum Viable Product)

Process a single paper and generate a React preview:

```bash
# Setup
python -m venv venv
source venv/bin/activate
pip install -r mvp/requirements.txt

# Configure
cp .env.example .env
# Edit .env with your GOOGLE_API_KEY

# Run
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"
```

**See**: [MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md) for full MVP guide.

### Complete System

Automated daily workflow with scheduling, QA, and git integration:

```bash
# Setup
pip install -r requirements.txt
python scripts/setup_db.py
python scripts/setup_git.py

# Configure (edit .env with all settings)
cp .env.example .env

# Run manually once
python scripts/manual_run.py

# Start scheduler
python scheduler/apscheduler_runner.py
```

**See**: [COMPLETE_IMPLEMENTATION.md](./COMPLETE_IMPLEMENTATION.md) for full system guide.

## Features

### MVP Features
- ✅ Fetch papers from ArXiv
- ✅ PDF parsing without LLM (PyPDF2 + pdfplumber)
- ✅ Summarization with Gemini 1.5 Flash
- ✅ Text chunking with pure Python (no LLM)
- ✅ React component generation with Gemini 2.0 Flash
- ✅ Vite preview server

### Complete System Features
- ✅ Daily automated scheduling (APScheduler, Celery, or GitHub Actions)
- ✅ Hot topic detection (Twitter, Reddit, ArXiv trends)
- ✅ Multi-paper processing (up to 10 papers/day)
- ✅ Intelligent paper ranking (Gemini 1.5 Pro)
- ✅ QA validation (Playwright + Gemini)
- ✅ Automated git branch creation and PR
- ✅ Human review workflow
- ✅ PostgreSQL state management
- ✅ Redis caching

## Architecture

### Agent Flow

```
Orchestrator
    ↓
Hot Topic Detector (Gemini 1.5 Pro)
    ↓
Paper Fetcher (No LLM - ArXiv API + PDF parsing)
    ↓
Trend Analyzer (Gemini 1.5 Pro - Ranking)
    ↓
Content Summarizer (Gemini 1.5 Flash - Fast batch)
    ↓
Section Chunker (No LLM - Pure Python)
    ↓
Frontend Generator (Gemini 2.0 Flash - React code)
    ↓
QA Agent (Playwright + Gemini 1.5 Flash)
    ↓
Manager Agent (No LLM - Git operations)
    ↓
GitHub Pull Request → Human Review
```

### Model Usage

| Task | Model | Reason |
|------|-------|--------|
| Hot topic detection | Gemini 1.5 Pro | Complex reasoning |
| Paper ranking | Gemini 1.5 Pro | Multi-paper comparison |
| Summarization | Gemini 1.5 Flash | Fast, cost-effective |
| React generation | Gemini 2.0 Flash Exp | Best code generation |
| QA review | Gemini 1.5 Flash | Fast validation |
| PDF parsing | None | PyPDF2 + pdfplumber |
| Text chunking | None | Pure Python logic |
| Git operations | None | GitPython + PyGithub |

## Tech Stack

**Core**:
- Python 3.11+
- Google Generative AI SDK (Gemini models)
- React + Vite + Tailwind CSS

**No LLM Used**:
- PDF Parsing: PyPDF2, pdfplumber, pytesseract
- Text Chunking: Pure Python algorithms
- Git: GitPython, PyGithub
- Browser Testing: Playwright

**LLM Used**:
- Summarization: Gemini 1.5 Flash
- Analysis/Ranking: Gemini 1.5 Pro
- Code Generation: Gemini 2.0 Flash
- Review: Gemini 1.5 Flash

**Scheduling Options**:
1. APScheduler (simple, Python-only)
2. Celery + Redis (production-grade)
3. Temporal (enterprise)
4. GitHub Actions (CI/CD)
5. Cloud Scheduler + Functions (serverless)

**Recommended**: APScheduler for MVP → Celery for production

## Project Structure

```
research-facilitator-agent/
├── mvp/                        # MVP implementation
│   ├── agents/                 # Core agents
│   ├── tools/                  # Utilities
│   ├── output/                 # Generated files
│   └── main.py                 # Entry point
│
├── agents/                     # Complete system agents
│   ├── orchestrator.py
│   ├── hot_topic_detector.py
│   ├── paper_fetcher.py
│   ├── trend_analyzer.py
│   ├── content_summarizer.py
│   ├── section_chunker.py
│   ├── frontend_generator.py
│   ├── qa_agent.py
│   └── manager_agent.py
│
├── tools/                      # Shared tools
├── scheduler/                  # Scheduling implementations
├── config/                     # Configuration
├── database/                   # Database models
├── tests/                      # Tests
│
├── .env.example                # Environment template
├── .gitignore
├── README.md                   # This file
├── MVP_IMPLEMENTATION.md       # MVP guide
└── COMPLETE_IMPLEMENTATION.md  # Complete guide
```

## Installation

### Prerequisites

```bash
# Python 3.11+
python --version

# Node.js 18+ (for React preview)
node --version

# Optional: Redis (for Celery scheduling)
redis-cli --version

# Optional: PostgreSQL (for complete system)
psql --version
```

### Setup

```bash
# Clone repository
git clone <your-repo-url>
cd research-facilitator-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
# For MVP only:
pip install -r mvp/requirements.txt

# For complete system:
pip install -r requirements.txt
playwright install

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# (Optional) Setup database for complete system
python scripts/setup_db.py
```

### Get API Keys

1. **Google AI API Key**: https://makersuite.google.com/app/apikey
2. **GitHub Token**: https://github.com/settings/tokens (for PR creation)
3. **Reddit API**: https://www.reddit.com/prefs/apps (optional, for trends)
4. **Twitter API**: https://developer.twitter.com/ (optional, for trends)

## Usage

### MVP - Single Paper

```bash
# Process one paper
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"

# Or with paper ID only
python mvp/main.py --paper "2301.12345"

# Custom output directory
python mvp/main.py --paper "2301.12345" --output "custom_output"
```

Output: React app in `mvp/output/frontend/<paper_id>/`

Preview: Open http://localhost:5173 (after `npm run dev`)

### Complete System - Automated Daily

```bash
# Manual trigger (test once)
python scripts/manual_run.py

# Start scheduler (runs daily at configured time)
python scheduler/apscheduler_runner.py

# Or with Celery (production)
# Terminal 1:
celery -A scheduler.celery_runner worker --loglevel=info

# Terminal 2:
celery -A scheduler.celery_runner beat --loglevel=info
```

### Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Configuration

Edit `.env` file:

```bash
# Required
GOOGLE_API_KEY=your_key_here

# For complete system
GITHUB_TOKEN=your_token
GITHUB_REPO=your-org/repo
WEBSITE_DIR=../your-website
SCHEDULE_TIME=09:00

# Optional
REDDIT_CLIENT_ID=your_id
REDDIT_CLIENT_SECRET=your_secret
```

See `.env.example` for all options.

## Testing

```bash
# Run tests
pytest

# Run specific test
pytest tests/unit/test_paper_fetcher.py

# With coverage
pytest --cov=agents --cov=tools
```

## Cost Estimation

### MVP (1 paper)
- Summarization (7 sections): $0.02
- React generation: $0.01
- **Total: ~$0.03 per paper**

### Complete System (10 papers/day)
- Hot topic detection: $0.05
- Paper ranking: $0.11
- Summarization (70 sections): $0.13
- Frontend generation: $0.02
- QA review: $0.02
- **Total: ~$0.33 per day**
- **Monthly: ~$10**
- **Yearly: ~$120**

## Monitoring

```bash
# View logs
tail -f logs/app.log

# View workflow logs
ls logs/workflow_*

# Check scheduler status
# (varies by scheduler type)
```

## Troubleshooting

### Common Issues

**1. API Key Error**
```
ValueError: GOOGLE_API_KEY environment variable not set
```
Solution: Set `GOOGLE_API_KEY` in `.env` file

**2. PDF Parsing Failed**
```
Error: Could not extract text from PDF
```
Solution: PDF might be scanned. Install tesseract for OCR:
```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr
```

**3. Rate Limiting**
```
ResourceExhausted: 429 Quota exceeded
```
Solution: Wait and retry. Implement exponential backoff (included in code).

**4. Node.js Not Found**
```
npm: command not found
```
Solution: Install Node.js 18+: https://nodejs.org/

**5. Git PR Creation Fails**
```
Error: Reference does not exist
```
Solution: Check GitHub token permissions (needs repo write access)

### Debug Mode

```bash
# Enable debug logging
LOG_LEVEL=DEBUG python mvp/main.py --paper "2301.12345"

# Or edit .env
LOG_LEVEL=DEBUG
```

## Documentation

- **[MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md)** - Complete MVP guide with code
- **[COMPLETE_IMPLEMENTATION.md](./COMPLETE_IMPLEMENTATION.md)** - Full system guide
- **API Docs** - (Generate with `sphinx` if needed)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit pull request

## Roadmap

### Phase 1: MVP (Week 1-2) ✅
- [x] Single paper processing
- [x] Basic summarization
- [x] React generation
- [x] Manual preview

### Phase 2: Multi-Paper (Week 3)
- [ ] Process multiple papers
- [ ] Batch operations
- [ ] Improved chunking

### Phase 3: Automation (Week 4-5)
- [ ] Hot topic detection
- [ ] Scheduling
- [ ] Daily automation

### Phase 4: QA & Git (Week 6-7)
- [ ] Automated QA
- [ ] Git integration
- [ ] PR creation

### Phase 5: Production (Week 8)
- [ ] Monitoring
- [ ] Error handling
- [ ] Deployment
- [ ] Documentation

## FAQ

**Q: Why use different Gemini models?**
A: Different models optimized for different tasks:
- Pro: Complex reasoning (topic detection, ranking)
- Flash: Fast batch operations (summarization)
- 2.0 Flash: Best code generation (React)

**Q: Why not use LLMs for PDF parsing?**
A: Traditional parsers (PyPDF2, pdfplumber) are:
- Faster
- Cheaper
- More reliable
- No API rate limits

**Q: Can I use other LLMs (Claude, GPT)?**
A: Yes! The architecture is modular. Replace `GeminiClient` with your preferred LLM.

**Q: How do I change the schedule?**
A: Edit `SCHEDULE_TIME` in `.env`:
```bash
SCHEDULE_TIME=14:30  # 2:30 PM
```

**Q: Can I run without scheduling?**
A: Yes! Use `python scripts/manual_run.py` to run on-demand.

**Q: How do I customize the React output?**
A: Edit prompts in `agents/frontend_generator.py` or modify the template in `frontend_template/`.

## License

MIT License - See LICENSE file

## Support

- **Issues**: https://github.com/your-org/research-facilitator-agent/issues
- **Discussions**: https://github.com/your-org/research-facilitator-agent/discussions
- **Email**: your-email@example.com

## Acknowledgments

- Google Generative AI team for Gemini models
- ArXiv for open research access
- Open source community

---

**Ready to start?** Follow the [MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md) guide!

```bash
# Quick start
cp .env.example .env
# Add your GOOGLE_API_KEY to .env
pip install -r mvp/requirements.txt
python mvp/main.py --paper "2301.12345"
```
