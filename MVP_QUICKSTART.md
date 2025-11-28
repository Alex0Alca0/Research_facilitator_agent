# MVP Quick Start Guide

Get your MVP running in 5 minutes!

## Prerequisites

- Python 3.11+ installed
- Node.js 18+ installed (for preview)
- Terminal/Command line access

## Step 1: Get Google API Key (2 minutes)

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key (starts with `AIza...`)

## Step 2: Setup (2 minutes)

```bash
# Run setup script
./setup_mvp.sh

# Or manual setup:
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r mvp/requirements.txt

# Configure
cp .env.example .env
# Edit .env and paste your API key:
# GOOGLE_API_KEY=AIza...your_key_here
```

## Step 3: Run MVP (1 minute)

```bash
# Activate venv (if not already)
source venv/bin/activate

# Run with any ArXiv paper
python mvp/main.py --paper "2301.12345"

# Or with full URL
python mvp/main.py --paper "https://arxiv.org/abs/2301.12345"
```

## Step 4: View Result

The script will:
1. ✅ Download paper from ArXiv
2. ✅ Parse PDF (no LLM)
3. ✅ Summarize with Gemini 1.5 Flash
4. ✅ Generate React app with Gemini 2.0 Flash
5. ✅ Ask if you want to preview

If you say "yes" to preview:
- Dependencies auto-install
- Dev server starts
- Open: http://localhost:5173

If you say "no":
```bash
cd mvp/output/frontend/<paper_id>
npm install
npm run dev
```

## Example Papers to Try

```bash
# Attention Is All You Need (Transformer paper)
python mvp/main.py --paper "1706.03762"

# BERT paper
python mvp/main.py --paper "1810.04805"

# GPT-3 paper
python mvp/main.py --paper "2005.14165"

# Recent paper (find on arxiv.org)
python mvp/main.py --paper "2401.xxxxx"
```

## Output Structure

```
mvp/output/
├── papers/
│   ├── 2301.12345.pdf        # Downloaded PDF
│   └── 2301.12345.json       # Parsed data
├── processed/
│   └── 2301.12345_chunks.json # Chunks + summaries
└── frontend/
    └── 2301.12345/            # React app
        ├── src/
        ├── package.json
        └── index.html
```

## Troubleshooting

### Error: "GOOGLE_API_KEY not set"
```bash
# Check .env exists and has your key
cat .env | grep GOOGLE_API_KEY

# Should show: GOOGLE_API_KEY=AIza...
```

### Error: "Module not found"
```bash
# Make sure venv is activated
which python  # Should show path with 'venv'

# Reinstall dependencies
pip install -r mvp/requirements.txt
```

### Error: "npm not found"
```bash
# Install Node.js from https://nodejs.org/
# Then try again
```

### PDF parsing issues
```bash
# Some PDFs are scanned images
# Install OCR (optional):
brew install tesseract  # macOS
# or
sudo apt-get install tesseract-ocr  # Ubuntu
```

### Rate limit errors
```bash
# Wait 30 seconds and try again
# Gemini has free tier rate limits
```

## Command Options

```bash
# Full help
python mvp/main.py --help

# Skip auto-preview
python mvp/main.py --paper "2301.12345" --no-preview

# Custom output directory
python mvp/main.py --paper "2301.12345" --output "my_output"
```

## What Gets Generated

### 1. Paper Data (JSON)
- Title, authors, abstract
- Full PDF text
- Parsed sections
- Statistics

### 2. Processed Chunks (JSON)
- 5-10 chunks per paper
- Summaries for each section
- Key terms extracted
- Word counts

### 3. React Application
- Modern, responsive design
- Tailwind CSS styling
- Expand/collapse sections
- Key terms as tags
- Mobile-friendly

## Cost per Run

- PDF parsing: **$0** (no LLM)
- Summarization (7 sections): **~$0.02**
- Key terms (7 sections): **~$0.003**
- React generation: **~$0.01**
- **Total: ~$0.03 per paper**

## Next Steps

1. **Try multiple papers**: Process 5-10 different papers
2. **Customize React**: Edit `mvp/agents/frontend_generator.py`
3. **Adjust summaries**: Change `SUMMARY_MAX_WORDS` in `.env`
4. **Build complete system**: See `COMPLETE_IMPLEMENTATION.md`

## Getting Help

- **MVP Issues**: See `MVP_IMPLEMENTATION.md` (Troubleshooting section)
- **General**: See `README.md` (FAQ section)
- **Complete System**: See `COMPLETE_IMPLEMENTATION.md`

---

**That's it!** You now have a working MVP that:
- ✅ Fetches papers from ArXiv
- ✅ Parses PDFs without LLM
- ✅ Summarizes with Gemini 1.5 Flash
- ✅ Generates React with Gemini 2.0 Flash
- ✅ Creates beautiful preview

Enjoy! 🚀
