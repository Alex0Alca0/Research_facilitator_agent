# Getting Started

Quick guide to start using Research Facilitator Agent.

## Choose Your Path

### 🚀 Path 1: MVP (Recommended to Start)

**Time**: 1-2 hours
**Goal**: Process one paper and see React output

```bash
# 1. Setup environment
cd research-facilitator-agent
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r mvp/requirements.txt

# 3. Get API key
# Visit: https://makersuite.google.com/app/apikey
# Create API key

# 4. Configure
cp .env.example .env
# Edit .env and set: GOOGLE_API_KEY=your_key_here

# 5. Run!
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"

# 6. Preview
cd mvp/output/frontend/2301.12345
npm install
npm run dev
# Open: http://localhost:5173
```

**Next**: Read [MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md) for details.

---

### 🏢 Path 2: Complete System

**Time**: 1-2 weeks
**Goal**: Fully automated daily workflow

```bash
# 1. Setup environment (same as MVP)
cd research-facilitator-agent
python -m venv venv
source venv/bin/activate

# 2. Install all dependencies
pip install -r requirements.txt
playwright install

# 3. Setup database
# Install PostgreSQL and Redis
# Then:
python scripts/setup_db.py

# 4. Configure all settings
cp .env.example .env
# Edit .env with all required values:
# - GOOGLE_API_KEY
# - GITHUB_TOKEN
# - GITHUB_REPO
# - WEBSITE_DIR
# - Database URLs
# - Optional API keys

# 5. Test manually first
python scripts/manual_run.py

# 6. Start scheduler
python scheduler/apscheduler_runner.py
```

**Next**: Read [COMPLETE_IMPLEMENTATION.md](./COMPLETE_IMPLEMENTATION.md) for details.

---

## Key Differences

| Feature | MVP | Complete System |
|---------|-----|-----------------|
| Papers processed | 1 | 10/day |
| Scheduling | Manual | Automated daily |
| Hot topics | No | Yes |
| QA validation | Manual | Automated |
| Git integration | No | Yes (PR creation) |
| Database | No | PostgreSQL |
| Setup time | 1-2 hours | 1-2 weeks |
| Cost/month | ~$0 (test only) | ~$10 |

## Quick Reference

### API Keys You'll Need

**MVP (Required)**:
- Google AI API: https://makersuite.google.com/app/apikey

**Complete System (Additional)**:
- GitHub Token: https://github.com/settings/tokens
  - Scope: `repo` (full repository access)
- Reddit API (optional): https://www.reddit.com/prefs/apps
- Twitter API (optional): https://developer.twitter.com/

### Models Used

| Task | Model | When |
|------|-------|------|
| Summarization | Gemini 1.5 Flash | MVP + Complete |
| Frontend Gen | Gemini 2.0 Flash | MVP + Complete |
| Hot Topics | Gemini 1.5 Pro | Complete only |
| Paper Ranking | Gemini 1.5 Pro | Complete only |
| QA Review | Gemini 1.5 Flash | Complete only |

### No LLM Used For

- PDF parsing (PyPDF2, pdfplumber)
- Text chunking (Python algorithms)
- Git operations (GitPython)
- Browser testing (Playwright)

## Scheduling Options (Complete System)

Choose one:

**1. APScheduler** (Recommended for start)
```bash
python scheduler/apscheduler_runner.py
```
- Pros: Simple, no extra services
- Cons: Single machine only

**2. Celery + Redis** (Production)
```bash
# Terminal 1: Worker
celery -A scheduler.celery_runner worker --loglevel=info

# Terminal 2: Beat
celery -A scheduler.celery_runner beat --loglevel=info
```
- Pros: Distributed, scalable
- Cons: Requires Redis

**3. GitHub Actions** (CI/CD)
- Edit `.github/workflows/daily-research.yml`
- Pros: Free, integrated
- Cons: Limited to 6 hours runtime

## Common Commands

```bash
# MVP - Process single paper
python mvp/main.py --paper "2301.12345"

# Complete - Manual workflow
python scripts/manual_run.py

# Complete - Start scheduler
python scheduler/apscheduler_runner.py

# Tests
pytest

# Logs
tail -f logs/app.log

# Docker (Complete)
docker-compose up -d
docker-compose logs -f
```

## Troubleshooting

### Issue: "GOOGLE_API_KEY not set"
```bash
# Check .env exists
ls -la .env

# Check .env has key
cat .env | grep GOOGLE_API_KEY

# Should see: GOOGLE_API_KEY=AIza...
```

### Issue: "Module not found"
```bash
# Ensure venv is activated
which python  # Should show path with venv

# Reinstall
pip install -r mvp/requirements.txt  # or requirements.txt
```

### Issue: "PDF parsing failed"
```bash
# Install OCR (if needed)
# macOS:
brew install tesseract

# Ubuntu:
sudo apt-get install tesseract-ocr
```

### Issue: "npm not found"
```bash
# Install Node.js 18+
# Visit: https://nodejs.org/

# Verify
node --version  # Should be v18+
```

## Next Steps After Setup

1. **Test MVP**: Process 3-5 different papers
2. **Customize Prompts**: Edit `agents/frontend_generator.py`
3. **Add Styling**: Modify React templates
4. **Setup Complete System**: Follow complete guide
5. **Deploy**: Use Docker or cloud platform

## File Structure Quick Reference

```
research-facilitator-agent/
├── mvp/                           # Start here
│   ├── main.py                    # MVP entry point
│   ├── requirements.txt           # MVP dependencies
│   └── agents/                    # MVP agents
│
├── agents/                        # Complete system agents
├── scheduler/                     # Scheduling (complete)
├── config/                        # Configuration
│
├── .env.example                   # Copy to .env
├── README.md                      # Overview
├── MVP_IMPLEMENTATION.md          # MVP detailed guide ⭐
├── COMPLETE_IMPLEMENTATION.md     # Complete guide ⭐
└── GETTING_STARTED.md             # This file
```

## Support

- **MVP Issues**: See [MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md#troubleshooting)
- **Complete Issues**: See [COMPLETE_IMPLEMENTATION.md](./COMPLETE_IMPLEMENTATION.md#troubleshooting)
- **General**: See [README.md](./README.md#faq)

---

**Ready?** Start with MVP:

```bash
cp .env.example .env
# Add GOOGLE_API_KEY to .env
pip install -r mvp/requirements.txt
python mvp/main.py --paper "2301.12345"
```

Then read [MVP_IMPLEMENTATION.md](./MVP_IMPLEMENTATION.md) for full details!
