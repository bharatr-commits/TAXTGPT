#!/bin/bash
# TaxGPT Project Setup Script

set -e  # Exit on error

echo "========================================"
echo "  TaxGPT Project Setup"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${BLUE}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo -e "${RED}Error: Python 3.11+ is required. Found: $python_version${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $python_version${NC}"
echo ""

# Create virtual environment
echo -e "${BLUE}Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi
echo ""

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo -e "${BLUE}Upgrading pip...${NC}"
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"
echo ""

# Install dependencies
echo -e "${BLUE}Installing dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create .env file if not exists
echo -e "${BLUE}Setting up environment variables...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created from template${NC}"
    echo -e "${RED}⚠️  Please edit .env file with your API keys${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi
echo ""

# Check Docker
echo -e "${BLUE}Checking Docker...${NC}"
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓ Docker is installed${NC}"
    
    # Start Neo4j
    echo -e "${BLUE}Starting Neo4j database...${NC}"
    docker-compose up -d
    echo -e "${GREEN}✓ Neo4j started${NC}"
    echo -e "${BLUE}   Neo4j UI: http://localhost:7474${NC}"
    echo -e "${BLUE}   Username: neo4j${NC}"
    echo -e "${BLUE}   Password: taxgptpassword${NC}"
else
    echo -e "${RED}⚠️  Docker not found. Please install Docker to use Neo4j${NC}"
fi
echo ""

# Check data files
echo -e "${BLUE}Checking data files...${NC}"
data_files=(
    "backend/data/raw/tax_data.csv"
    "backend/data/raw/i1040gi.pdf"
    "backend/database/tax_data.db"
)

all_data_exists=true
for file in "${data_files[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ $file${NC}"
    else
        echo -e "${RED}✗ $file (missing)${NC}"
        all_data_exists=false
    fi
done

if [ "$all_data_exists" = false ]; then
    echo -e "${RED}⚠️  Some data files are missing. Run: python backend/scripts/download_data.py${NC}"
fi
echo ""

# Summary
echo "========================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run notebooks: jupyter notebook notebooks/"
echo "4. Check documentation: docs/PROJECT_STRUCTURE.md"
echo ""
echo "To start development:"
echo "  - Database: backend/database/tax_data.db (5,000 records)"
echo "  - Vector stores: backend/data/vectorstore/"
echo "  - Scripts: backend/scripts/"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}"
