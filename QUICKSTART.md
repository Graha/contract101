# Quick Start Guide

Get the LoanManager system running in 5 minutes.

## Prerequisites
- Node.js 16+
- Python 3.8+
- macOS/Linux or WSL2 on Windows

## 1. Quick Setup (2 minutes)

```bash
# Clone/navigate to project
cd /path/to/loan

# Run setup script
chmod +x setup.sh
./setup.sh
```

## 2. Start Blockchain (1 minute)

In a new terminal:

```bash
# Using Anvil (recommended)
anvil

# OR using Hardhat
npx hardhat node
```

Note the RPC endpoint (usually `http://127.0.0.1:8545`)

## 3. Deploy Contract (1 minute)

In another terminal:

```bash
npm run deploy:anvil
```

Copy the contract address from the output. Update `.env`:

```bash
# Update CONTRACT_ADDRESS in .env
echo "CONTRACT_ADDRESS=0x<your-address>" >> .env
```

## 4. Run Demo (1 minute)

```bash
# Activate Python environment
source venv/bin/activate

# Run complete scenario
python demo.py
```

You'll see:
- ✓ 2 entities created with funding
- ✓ 4 accounts created with credit limits
- ✓ 3 loans issued
- ✓ Balances displayed
- ✓ 2 loan repayments
- ✓ Final balances shown

## 5. Use the API (Optional)

```bash
# Start FastAPI server
python main.py
```

Visit `http://localhost:8000/docs` for interactive API documentation

---

## Common Tasks

### Check Entity Balance
```bash
curl "http://localhost:8000/entities/EntityA_Region1/balance"
```

### Check Account Balance
```bash
curl "http://localhost:8000/accounts/A_R1_1/balance"
```

### Issue a Loan
```bash
curl -X POST "http://localhost:8000/loans" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": "A_R1_1",
    "loan_amount": 5,
    "source_entity_id": "EntityA_Region1"
  }'
```

### Repay a Loan
```bash
curl -X POST "http://localhost:8000/loans/repay" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": "A_R1_1",
    "repayment_amount": 5,
    "target_entity_id": "EntityA_Region1"
  }'
```

---

## Troubleshooting

**Contract not deploying?**
- Ensure blockchain is running
- Check RPC URL in .env

**Python errors?**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

**API connection issues?**
- Verify CONTRACT_ADDRESS in .env
- Check blockchain is running on RPC_URL

---

## Next Steps

- Read [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md) for detailed info
- Check [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for all endpoints
- Review [contracts/LoanManager.sol](./contracts/LoanManager.sol) for smart contract details

---

## Documentation

- **[IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md)** - Complete setup and deployment guide
- **[API_DOCUMENTATION.md](./API_DOCUMENTATION.md)** - REST API reference
- **[contracts/LoanManager.sol](./contracts/LoanManager.sol)** - Smart contract source code
