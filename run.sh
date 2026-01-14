#!/bin/bash

# Gmail to Sheets - Convenient Run Script

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}Gmail to Google Sheets Automation${NC}"
echo "===================================="
echo ""

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}Activating virtual environment...${NC}"
    source venv/bin/activate
fi

# Check if credentials exist
if [ ! -f "credentials/credentials.json" ]; then
    echo -e "${RED}ERROR: credentials/credentials.json not found${NC}"
    echo "Please download it from Google Cloud Console"
    exit 1
fi

# Check which mode to run
if [ "$1" = "advanced" ]; then
    echo -e "${GREEN}Running in ADVANCED mode (with bonus features)${NC}"
    python src/advanced_main.py
elif [ "$1" = "test" ]; then
    echo -e "${GREEN}Running in TEST mode${NC}"
    python -m pytest tests/ -v
elif [ "$1" = "help" ]; then
    echo "Usage:"
    echo "  ./run.sh          - Run basic version"
    echo "  ./run.sh advanced - Run with bonus features"
    echo "  ./run.sh test     - Run tests"
    echo "  ./run.sh help     - Show this message"
else
    echo -e "${GREEN}Running in BASIC mode${NC}"
    python src/main.py
fi

# Deactivate virtual environment if it was activated
if [ -d "venv" ]; then
    deactivate 2>/dev/null || true
fi