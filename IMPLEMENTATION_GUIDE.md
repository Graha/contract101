# LoanManager - Complete Implementation Guide

A multi-region entity and loan management system built with Solidity, Hardhat, Foundry, Anvil, Hyperledger Besu, Tessera, with web3.py and FastAPI integration.

## Project Structure

```
loan/
├── contracts/
│   └── LoanManager.sol          # Main smart contract
├── scripts/
│   └── deploy.js                # Hardhat deployment script
├── web3_integration.py          # Web3.py client for contract interaction
├── main.py                      # FastAPI backend server
├── demo.py                      # Complete demo script
├── hardhat.config.js            # Hardhat configuration
├── package.json                 # Node.js dependencies
├── requirements.txt             # Python dependencies
├── .env.anvil                   # Anvil configuration
├── .env.besu                    # Besu configuration
└── setup.sh                     # Setup script
```

## Features

### Smart Contract (LoanManager.sol)
- **Entity Management**: Create entities with regions and initial funding
- **Account Management**: Create accounts under entities with credit limits
- **Loan Operations**: Issue loans and manage repayments
- **Balance Tracking**: Track entity and account balances
- **Transaction History**: Record all transactions on-chain

### Web3.py Integration (web3_integration.py)
- Direct interaction with smart contract
- Automatic transaction signing and submission
- Event listening and decoding
- Balance queries and state management

### FastAPI Backend (main.py)
- REST API for all operations
- CRUD endpoints for entities and accounts
- Loan management endpoints
- Transaction tracking and search
- Automatic swagger documentation at `/docs`

## Installation & Setup

### Prerequisites
- Node.js 16+
- Python 3.8+
- Foundry (for compilation)
- Anvil (for local development)
- Optional: Hyperledger Besu (for production)

### Quick Start

1. **Run setup script** (macOS/Linux):
```bash
chmod +x setup.sh
./setup.sh
```

2. **Manual setup**:
```bash
# Install Node dependencies
npm install

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Compile contracts
npx hardhat compile
```

## Deployment

### Development (Anvil)

1. **Start Anvil**:
```bash
anvil
```

2. **Deploy contract**:
```bash
npm run deploy:anvil
```

3. **Update .env**:
```bash
cp .env.anvil .env
# Edit .env to set CONTRACT_ADDRESS from deployment output
```

### Production (Hyperledger Besu)

1. **Configure Besu node**:
```bash
cp .env.besu .env
# Update RPC_URL and PRIVATE_KEY
```

2. **Deploy contract**:
```bash
npm run deploy:besu
```

3. **Update CONTRACT_ADDRESS** in .env

## Running the Demo

The demo script (demo.py) executes all scenario requirements:

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run the complete demo
python demo.py
```

This will:
1. Create Entity A Region1 (100K funds)
2. Create Entity A Region2 (200K funds)
3. Create 4 accounts with credit limits
4. Issue 3 loans (7K, 2K, 1K)
5. Display balances after loans
6. Process 2 loan repayments
7. Display final balances
8. Show transaction summary

## Running the FastAPI Backend

```bash
# Activate virtual environment
source venv/bin/activate

# Start API server
python main.py
```

API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health

## API Endpoints

### Entities
- `POST /entities` - Create entity
- `GET /entities` - List all entities
- `GET /entities/{entity_id}` - Get entity details
- `GET /entities/{entity_id}/balance` - Get entity balance

### Accounts
- `POST /accounts` - Create account
- `GET /accounts` - List all accounts
- `GET /accounts/{account_id}` - Get account details
- `GET /accounts/{account_id}/balance` - Get account balance

### Loans
- `POST /loans` - Issue loan
- `POST /loans/repay` - Repay loan

### Transactions
- `GET /transactions/{transaction_id}` - Get transaction details
- `GET /transactions/count` - Get total transaction count

## Example API Usage

```bash
# Create entity
curl -X POST "http://localhost:8000/entities" \
  -H "Content-Type: application/json" \
  -d '{"entity_id": "EntityA_Region1", "region": "Region1", "fund_amount": 100}'

# Create account
curl -X POST "http://localhost:8000/accounts" \
  -H "Content-Type: application/json" \
  -d '{"account_id": "A_R1_1", "entity_id": "EntityA_Region1", "line_of_credit": 10}'

# Issue loan
curl -X POST "http://localhost:8000/loans" \
  -H "Content-Type: application/json" \
  -d '{"account_id": "A_R1_1", "loan_amount": 7, "source_entity_id": "EntityA_Region1"}'

# Get entity balance
curl "http://localhost:8000/entities/EntityA_Region1/balance"

# Get account balance
curl "http://localhost:8000/accounts/A_R1_1/balance"

# Repay loan
curl -X POST "http://localhost:8000/loans/repay" \
  -H "Content-Type: application/json" \
  -d '{"account_id": "A_R1_1", "repayment_amount": 7, "target_entity_id": "EntityA_Region1"}'
```

## Configuration

### Environment Variables (.env)

```
# RPC Configuration
RPC_URL=http://127.0.0.1:8545

# Contract Configuration
CONTRACT_ADDRESS=<deployed_contract_address>

# Transaction Signing
PRIVATE_KEY=<account_private_key>

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Network
NETWORK=anvil  # or besu, localhost
```

## Security Considerations

### Development
- Use Anvil test accounts for development
- Never commit .env files with real private keys
- Test thoroughly before production deployment

### Production (Besu)
- Use secure key management (e.g., AWS KMS, HashiCorp Vault)
- Enable Tessera for transaction privacy
- Use hardware security modules (HSM) for key storage
- Implement OpenZeppelin Defender for contract monitoring
- Use multisig wallets (Safe/Gnosis) for critical operations

## Advanced Deployment with Besu & Tessera

### Besu Node Setup
```bash
# Full documentation:
# https://besu.hyperledger.org/
```

### Tessera Integration
```bash
# Tessera is used for private transaction handling
# Configuration in .env.besu includes:
TESSERA_URL=http://localhost:9101
```

## Static Analysis & Security

### With Slither
```bash
# Install Slither
pip install slither-analyzer

# Run analysis
slither contracts/
```

### With Mythril
```bash
# Install Mythril
pip install mythril

# Analyze bytecode
myth analyze contracts/LoanManager.sol
```

## Testing

```bash
# Run Hardhat tests
npm test

# Run with coverage
npx hardhat coverage
```

## Monitoring & Upgrades

### OpenZeppelin Defender
- Automated contract monitoring
- Alert management
- Safe upgrade paths
- Multisig transaction management

### Safe (Gnosis) Multisig
- Deployment key management
- Multisig verification
- Upgrade proposals

## Troubleshooting

### Connection Issues
```bash
# Test RPC connection
curl http://127.0.0.1:8545 \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}'
```

### Contract Not Found
- Verify CONTRACT_ADDRESS is correct
- Check contract is deployed on the network
- Verify RPC_URL points to correct network

### Transaction Failures
- Check account has sufficient ETH for gas
- Verify PRIVATE_KEY is correct
- Check line of credit limits
- Ensure entity has sufficient funds

## Additional Resources

- [Solidity Docs](https://docs.soliditylang.org/)
- [Hardhat Docs](https://hardhat.org/)
- [Web3.py Docs](https://web3py.readthedocs.io/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Hyperledger Besu](https://besu.hyperledger.org/)
- [Tessera](https://docs.tessera.consensys.net/)
- [OpenZeppelin](https://docs.openzeppelin.com/)

## License

MIT
