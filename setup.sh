#!/bin/bash

# AI Sentinel Setup Script
# Automates initial setup for local development

set -e

echo "🛡️  AI Sentinel - Setup Script"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys:"
    echo "   - OPENAI_API_KEY"
    echo "   - API_KEY (create a secure random key)"
    echo "   - API_SECRET_KEY (minimum 32 characters)"
else
    echo "✓ .env file already exists"
fi

# Create __init__.py files
echo ""
echo "Creating Python package structure..."
touch app/__init__.py
touch app/config/__init__.py
touch app/filters/__init__.py
touch app/gateway/__init__.py
touch app/models/__init__.py
touch app/services/__init__.py
touch tests/__init__.py
echo "✓ Package structure created"

# Initialize database
echo ""
echo "Initializing database..."
python -c "from app.services.database import db_service; db_service.create_tables()" 2>/dev/null || echo "⚠️  Database initialization skipped (will be created on first run)"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Run: source venv/bin/activate"
echo "3. Run: uvicorn app.main:app --reload"
echo "4. Visit: http://localhost:8000/docs"
echo ""
