#!/bin/bash

# Research Facilitator Agent - MVP Setup Script

set -e

echo "🚀 Research Facilitator Agent - MVP Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your GOOGLE_API_KEY"
    echo ""
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip > /dev/null
pip install -r mvp/requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check Node.js
if command -v node &> /dev/null; then
    node_version=$(node --version)
    echo "✓ Node.js $node_version installed"
else
    echo "⚠️  Node.js not found"
    echo "   Install from: https://nodejs.org/"
fi
echo ""

# Check .env configuration
if grep -q "your_api_key_here" .env 2>/dev/null; then
    echo "⚠️  WARNING: .env still has placeholder values"
    echo "   Please edit .env and set your GOOGLE_API_KEY"
    echo ""
fi

echo "=========================================="
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and set your GOOGLE_API_KEY"
echo "   Get key from: https://makersuite.google.com/app/apikey"
echo ""
echo "2. Run MVP:"
echo "   python mvp/main.py --paper \"2301.12345\""
echo ""
echo "3. For help:"
echo "   python mvp/main.py --help"
echo ""
