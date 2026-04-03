#!/bin/bash

# Setup script for LoanManager project
# Installs dependencies and prepares the environment

set -e

echo "==========================================="
echo "LoanManager Project Setup"
echo "==========================================="

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js."
    exit 1
fi

echo "✓ Node.js installed: $(node --version)"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3."
    exit 1
fi

echo "✓ Python 3 installed: $(python3 --version)"

# Install Node.js dependencies
echo ""
echo "Installing Node.js dependencies..."
if [ -f "package.json" ]; then
    npm install
    echo "✓ Node.js dependencies installed"
else
    echo "⚠️  package.json not found, skipping npm install"
fi

# Create virtual environment for Python
echo ""
echo "Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✓ Python dependencies installed"
else
    echo "⚠️  requirements.txt not found"
fi

# Create .env file if it doesn't exist
echo ""
echo "Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cat > .env << 'EOF'
# RPC Configuration
RPC_URL=http://127.0.0.1:8545

# Contract Configuration
CONTRACT_ADDRESS=

# Private Key for transactions (optional)
PRIVATE_KEY=

# FastAPI Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Network Configuration (anvil, localhost, besu)
NETWORK=anvil
EOF
    echo "✓ Created .env file (update CONTRACT_ADDRESS and PRIVATE_KEY)"
else
    echo "✓ .env file already exists"
fi

# Compile contracts
echo ""
echo "Compiling Solidity contracts..."
npx hardhat compile
echo "✓ Contracts compiled"

echo ""
echo "==========================================="
echo "Setup completed successfully!"
echo "==========================================="
echo ""
echo "Next steps:"
echo "1. Start Anvil: anvil"
echo "2. Deploy contract: npm run deploy:anvil"
echo "3. Update CONTRACT_ADDRESS in .env"
echo "4. Update PRIVATE_KEY in .env with your private key"
echo "5. Run demo: python3 demo.py"
echo "6. Start API: python3 main.py"
echo ""
