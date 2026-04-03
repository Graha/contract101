# LoanManager API Documentation

## Overview

The LoanManager API provides a RESTful interface to manage a multi-region lending system with entities, accounts, loans, and transactions.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Currently, the API does not require authentication. For production deployment, implement JWT or API key authentication.

---

## Endpoints

### Health Check

#### Get API Health
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "contract_address": "0x...",
  "rpc_url": "http://127.0.0.1:8545"
}
```

---

### Entities

#### Create Entity
```
POST /entities
Content-Type: application/json

{
  "entity_id": "EntityA_Region1",
  "region": "Region1",
  "fund_amount": 100
}
```

**Response:**
```json
{
  "status": "success",
  "transaction_hash": "0x...",
  "entity_id": "EntityA_Region1",
  "message": "Entity EntityA_Region1 created in Region1 with 100K funds"
}
```

**Errors:**
- `400`: Entity already exists or invalid fund amount
- `500`: Loan manager not initialized

---

#### List All Entities
```
GET /entities
```

**Response:**
```json
[
  {
    "address": "0x...",
    "entity_id": "EntityA_Region1",
    "total_funds": 100,
    "total_loaned": 9,
    "region": "Region1",
    "active": true
  },
  {
    "address": "0x...",
    "entity_id": "EntityA_Region2",
    "total_funds": 200,
    "total_loaned": 1,
    "region": "Region2",
    "active": true
  }
]
```

---

#### Get Entity Details
```
GET /entities/{entity_id}
```

**Parameters:**
- `entity_id` (path, required): Entity identifier

**Response:**
```json
{
  "address": "0x...",
  "entity_id": "EntityA_Region1",
  "total_funds": 100,
  "total_loaned": 9,
  "region": "Region1",
  "active": true
}
```

**Errors:**
- `404`: Entity not found
- `500`: Loan manager not initialized

---

#### Get Entity Balance
```
GET /entities/{entity_id}/balance
```

**Parameters:**
- `entity_id` (path, required): Entity identifier

**Response:**
```json
{
  "entity_id": "EntityA_Region1",
  "available_balance": 91,
  "total_balance": 100
}
```

**Errors:**
- `404`: Entity not found
- `500`: Loan manager not initialized

---

### Accounts

#### Create Account
```
POST /accounts
Content-Type: application/json

{
  "account_id": "A_R1_1",
  "entity_id": "EntityA_Region1",
  "line_of_credit": 10
}
```

**Response:**
```json
{
  "status": "success",
  "transaction_hash": "0x...",
  "account_id": "A_R1_1",
  "message": "Account A_R1_1 created under EntityA_Region1 with 10K credit limit"
}
```

**Errors:**
- `400`: Account exists, entity doesn't exist, or invalid credit
- `500`: Loan manager not initialized

---

#### List All Accounts
```
GET /accounts
```

**Response:**
```json
[
  {
    "address": "0x...",
    "account_id": "A_R1_1",
    "balance": 7,
    "line_of_credit": 10,
    "outstanding_loan": 7,
    "region": "Region1",
    "active": true
  },
  {
    "address": "0x...",
    "account_id": "A_R1_2",
    "balance": 0,
    "line_of_credit": 10,
    "outstanding_loan": 0,
    "region": "Region1",
    "active": true
  }
]
```

---

#### Get Account Details
```
GET /accounts/{account_id}
```

**Parameters:**
- `account_id` (path, required): Account identifier

**Response:**
```json
{
  "address": "0x...",
  "account_id": "A_R1_1",
  "balance": 7,
  "line_of_credit": 10,
  "outstanding_loan": 7,
  "region": "Region1",
  "active": true
}
```

**Errors:**
- `404`: Account not found
- `500`: Loan manager not initialized

---

#### Get Account Balance
```
GET /accounts/{account_id}/balance
```

**Parameters:**
- `account_id` (path, required): Account identifier

**Response:**
```json
{
  "account_id": "A_R1_1",
  "balance": 7,
  "outstanding_loan": 7
}
```

**Errors:**
- `404`: Account not found
- `500`: Loan manager not initialized

---

### Loans

#### Issue Loan
```
POST /loans
Content-Type: application/json

{
  "account_id": "A_R1_1",
  "loan_amount": 7,
  "source_entity_id": "EntityA_Region1"
}
```

**Response:**
```json
{
  "status": "success",
  "transaction_hash": "0x...",
  "transaction_id": 1,
  "account_id": "A_R1_1",
  "loan_amount": 7,
  "message": "Loan of 7K issued to account A_R1_1"
}
```

**Errors:**
- `400`: Account/entity doesn't exist, exceeds credit, or insufficient funds
- `500`: Loan manager not initialized

---

#### Repay Loan
```
POST /loans/repay
Content-Type: application/json

{
  "account_id": "A_R1_2",
  "repayment_amount": 2,
  "target_entity_id": "EntityA_Region1"
}
```

**Response:**
```json
{
  "status": "success",
  "transaction_hash": "0x...",
  "transaction_id": 4,
  "account_id": "A_R1_2",
  "repayment_amount": 2,
  "message": "Repayment of 2K received from account A_R1_2"
}
```

**Errors:**
- `400`: Account/entity doesn't exist or insufficient balance
- `500`: Loan manager not initialized

---

### Transactions

#### Get Transaction Details
```
GET /transactions/{transaction_id}
```

**Parameters:**
- `transaction_id` (path, required): Transaction ID

**Response:**
```json
{
  "transaction_id": 1,
  "from_account": "EntityA_Region1",
  "to_account": "A_R1_1",
  "amount": 7,
  "transaction_type": "loan",
  "timestamp": 1701234567,
  "completed": true
}
```

**Errors:**
- `404`: Transaction not found
- `500`: Loan manager not initialized

---

#### Get Transaction Count
```
GET /transactions/count
```

**Response:**
```json
{
  "total_transactions": 5
}
```

**Errors:**
- `500`: Loan manager not initialized

---

## Data Models

### Entity
```json
{
  "address": "string (ethereum address)",
  "entity_id": "string",
  "total_funds": "number (in tokens)",
  "total_loaned": "number (in tokens)",
  "region": "string",
  "active": "boolean"
}
```

### Account
```json
{
  "address": "string (ethereum address)",
  "account_id": "string",
  "balance": "number (in tokens)",
  "line_of_credit": "number (in tokens)",
  "outstanding_loan": "number (in tokens)",
  "region": "string",
  "active": "boolean"
}
```

### Transaction
```json
{
  "transaction_id": "number",
  "from_account": "string",
  "to_account": "string",
  "amount": "number (in tokens)",
  "transaction_type": "string (loan | repayment)",
  "timestamp": "number (unix timestamp)",
  "completed": "boolean"
}
```

---

## Example Workflows

### Complete Loan Scenario

```bash
# 1. Create Entity A Region1
curl -X POST "http://localhost:8000/entities" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "EntityA_Region1",
    "region": "Region1",
    "fund_amount": 100
  }'

# 2. Create Account
curl -X POST "http://localhost:8000/accounts" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": "A_R1_1",
    "entity_id": "EntityA_Region1",
    "line_of_credit": 10
  }'

# 3. Issue Loan
curl -X POST "http://localhost:8000/loans" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": "A_R1_1",
    "loan_amount": 7,
    "source_entity_id": "EntityA_Region1"
  }'

# 4. Check Entity Balance
curl "http://localhost:8000/entities/EntityA_Region1/balance"

# 5. Check Account Balance
curl "http://localhost:8000/accounts/A_R1_1/balance"

# 6. Repay Loan
curl -X POST "http://localhost:8000/loans/repay" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": "A_R1_1",
    "repayment_amount": 7,
    "target_entity_id": "EntityA_Region1"
  }'

# 7. Check Final Balances
curl "http://localhost:8000/entities/EntityA_Region1/balance"
curl "http://localhost:8000/accounts/A_R1_1/balance"

# 8. Get Transaction Details
curl "http://localhost:8000/transactions/1"
curl "http://localhost:8000/transactions/count"
```

---

## HTTP Status Codes

- `200`: Success
- `201`: Created
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

---

## Error Response Format

```json
{
  "detail": "Error message description"
}
```

---

## Rate Limiting

Currently not implemented. Production deployment should include rate limiting.

---

## WebUI Documentation

Interactive API documentation is available at:
```
http://localhost:8000/docs
```

Alternative ReDoc documentation:
```
http://localhost:8000/redoc
```

---

## Environment Variables

```
RPC_URL=http://127.0.0.1:8545
CONTRACT_ADDRESS=0x...
PRIVATE_KEY=0x...
API_HOST=0.0.0.0
API_PORT=8000
```

---

## Troubleshooting

### 500 Error: Loan manager not initialized
- Ensure `CONTRACT_ADDRESS` is set in `.env`
- Verify the address is deployed on the specified `RPC_URL`
- Check that `RPC_URL` is accessible

### 400 Error: Entity already exists
- Entity IDs must be unique
- Use a different `entity_id`

### 400 Error: Loan exceeds line of credit
- The requested loan amount exceeds the account's credit limit
- Check account details with `GET /accounts/{account_id}`

### 400 Error: Entity has insufficient funds
- The entity doesn't have enough available funds for the loan
- Check entity balance with `GET /entities/{entity_id}/balance`

---

## Support

For issues or questions, refer to:
- [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md)
- [Project Repository](https://github.com/your-org/loan-manager)
