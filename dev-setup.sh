#!/bin/bash

# Development setup script for LoanManager
# Sets up Anvil, deploys contract, and runs demo

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}LoanManager Development Setup${NC}"
echo -e "${GREEN}========================================${NC}\n"

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js${NC}: $(node --version)"

if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm not found${NC}"
    exit 1
fi
echo -e "${GREEN}✓ npm${NC}: $(npm --version)"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3${NC}: $(python3 --version)"

# Check if Anvil is available
ANVIL_AVAILABLE=false
if command -v anvil &> /dev/null; then
    echo -e "${GREEN}✓ Anvil${NC}: $(anvil --version)"
    ANVIL_AVAILABLE=true
else
    echo -e "${YELLOW}⚠️  Anvil not found${NC}"
    echo "Install with: npm install -g @nomicfoundation/hardhat-anvil"
    echo "Or use: npx hardhat node"
fi

echo ""
echo "Installing dependencies..."

# Install Node modules
if [ ! -d "node_modules" ]; then
    npm install --legacy-peer-deps
    echo -e "${GREEN}✓ Node dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Node dependencies already installed${NC}"
fi

# Setup Python
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Python virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Python virtual environment exists${NC}"
fi

source venv/bin/activate

pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Compile contracts
echo ""
echo "Compiling Solidity contracts..."
npx hardhat compile
echo -e "${GREEN}✓ Contracts compiled${NC}"

# Copy environment file
if [ ! -f ".env" ]; then
    cp .env.anvil .env
    echo -e "${GREEN}✓ Created .env from .env.anvil${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Development Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Next steps:"
echo ""
if [ "$ANVIL_AVAILABLE" = true ]; then
    echo "1. Start Anvil in a new terminal:"
    echo -e "   ${YELLOW}anvil${NC}"
else
    echo "1. Start Hardhat node in a new terminal:"
    echo -e "   ${YELLOW}npx hardhat node${NC}"
fi
echo ""
echo "2. Deploy contract (in another terminal):"
echo -e "   ${YELLOW}npm run deploy:anvil${NC}"
echo ""
echo "3. Update .env with CONTRACT_ADDRESS from deployment output"
echo ""
echo "4. Run the demo:"
echo -e "   ${YELLOW}python demo.py${NC}"
echo ""
echo "5. Start FastAPI server (optional):"
echo -e "   ${YELLOW}python main.py${NC}"
echo ""
echo "6. Run tests:"
echo -e "   ${YELLOW}npm test${NC}"
echo ""
