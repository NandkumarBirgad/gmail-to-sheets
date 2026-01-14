#!/bin/bash

# Gmail to Sheets Setup Script
# This script helps you set up the project quickly

echo "========================================="
echo "Gmail to Sheets - Setup Script"
echo "========================================="
echo ""

# Check Python version
echo "[1/5] Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi
echo "✓ Python 3 is installed"
echo ""

# Create virtual environment
echo "[2/5] Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi
echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "[3/5] Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "[4/5] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo "✓ Dependencies installed"
echo ""

# Create necessary directories
echo "[5/5] Creating directories..."
mkdir -p credentials
mkdir -p proof
mkdir -p logs
echo "✓ Directories created"
echo ""

echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Download credentials.json from Google Cloud Console"
echo "2. Place it in credentials/credentials.json"
echo "3. Update SPREADSHEET_ID in config.py"
echo "4. Run: python src/main.py"
echo ""
echo "To activate virtual environment in future:"
echo "  source venv/bin/activate"
echo ""