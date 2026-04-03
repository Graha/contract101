"""
FastAPI backend for LoanManager
Provides REST API for CRUD operations and transaction management
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
from dotenv import load_dotenv
from web3_integration import LoanManagerClient

load_dotenv()

app = FastAPI(
    title="LoanManager API",
    description="Multi-region entity and loan management system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Web3 client
try:
    RPC_URL = os.getenv("RPC_URL", "http://127.0.0.1:8545")
    CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
    PRIVATE_KEY = os.getenv("PRIVATE_KEY")

    if not CONTRACT_ADDRESS:
        raise ValueError("CONTRACT_ADDRESS environment variable not set")

    loan_manager = LoanManagerClient(
        contract_address=CONTRACT_ADDRESS,
        rpc_url=RPC_URL,
        private_key=PRIVATE_KEY
    )
except Exception as e:
    print(f"Warning: Failed to initialize LoanManager client: {e}")
    loan_manager = None


# Pydantic models
class EntityCreate(BaseModel):
    entity_id: str
    region: str
    fund_amount: int


class AccountCreate(BaseModel):
    account_id: str
    entity_id: str
    line_of_credit: int


class LoanRequest(BaseModel):
    account_id: str
    loan_amount: int
    source_entity_id: str


class LoanRepayment(BaseModel):
    account_id: str
    repayment_amount: int
    target_entity_id: str


class EntityResponse(BaseModel):
    address: str
    entity_id: str
    total_funds: float
    total_loaned: float
    region: str
    active: bool


class AccountResponse(BaseModel):
    address: str
    account_id: str
    balance: float
    line_of_credit: float
    outstanding_loan: float
    region: str
    active: bool


class TransactionResponse(BaseModel):
    transaction_id: int
    from_account: str
    to_account: str
    amount: float
    transaction_type: str
    timestamp: int
    completed: bool


class BalanceResponse(BaseModel):
    available: float
    total: float


# Health check
@app.get("/health")
async def health_check():
    """Check API health"""
    return {
        "status": "healthy",
        "contract_address": CONTRACT_ADDRESS,
        "rpc_url": RPC_URL
    }


# Entity endpoints
@app.post("/entities", tags=["Entities"])
async def create_entity(entity: EntityCreate):
    """Create a new entity"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        tx_hash = loan_manager.create_entity(
            entity.entity_id,
            entity.region,
            entity.fund_amount
        )
        return {
            "status": "success",
            "transaction_hash": tx_hash,
            "entity_id": entity.entity_id,
            "message": f"Entity {entity.entity_id} created in {entity.region} with {entity.fund_amount}K funds"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/entities/{entity_id}", response_model=EntityResponse, tags=["Entities"])
async def get_entity(entity_id: str):
    """Get entity details"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        entity = loan_manager.get_entity(entity_id)
        return EntityResponse(
            address=entity['address'],
            entity_id=entity['entityId'],
            total_funds=entity['totalFunds'],
            total_loaned=entity['totalLoaned'],
            region=entity['region'],
            active=entity['active']
        )
    except Exception as e:
        raise HTTPException(
            status_code=404, detail=f"Entity not found: {str(e)}")


@app.get("/entities/{entity_id}/balance", tags=["Entities"])
async def get_entity_balance(entity_id: str):
    """Get entity balance"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        balance = loan_manager.get_entity_balance(entity_id)
        return {
            "entity_id": entity_id,
            "available_balance": balance['available'],
            "total_balance": balance['total']
        }
    except Exception as e:
        raise HTTPException(
            status_code=404, detail=f"Entity not found: {str(e)}")


@app.get("/entities", tags=["Entities"])
async def list_entities():
    """List all entities"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        entity_ids = loan_manager.get_all_entities()
        entities = []
        for entity_id in entity_ids:
            entity = loan_manager.get_entity(entity_id)
            entities.append(EntityResponse(
                address=entity['address'],
                entity_id=entity['entityId'],
                total_funds=entity['totalFunds'],
                total_loaned=entity['totalLoaned'],
                region=entity['region'],
                active=entity['active']
            ))
        return entities
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Account endpoints
@app.post("/accounts", tags=["Accounts"])
async def create_account(account: AccountCreate):
    """Create a new account"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        tx_hash = loan_manager.create_account(
            account.account_id,
            account.entity_id,
            account.line_of_credit
        )
        return {
            "status": "success",
            "transaction_hash": tx_hash,
            "account_id": account.account_id,
            "message": f"Account {account.account_id} created under {account.entity_id} with {account.line_of_credit}K credit limit"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/accounts/{account_id}", response_model=AccountResponse, tags=["Accounts"])
async def get_account(account_id: str):
    """Get account details"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        account = loan_manager.get_account(account_id)
        return AccountResponse(
            address=account['address'],
            account_id=account['accountId'],
            balance=account['balance'],
            line_of_credit=account['lineOfCredit'],
            outstanding_loan=account['outstandingLoan'],
            region=account['region'],
            active=account['active']
        )
    except Exception as e:
        raise HTTPException(
            status_code=404, detail=f"Account not found: {str(e)}")


@app.get("/accounts/{account_id}/balance", tags=["Accounts"])
async def get_account_balance(account_id: str):
    """Get account balance"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        balance = loan_manager.get_account_balance(account_id)
        return {
            "account_id": account_id,
            "balance": balance['balance'],
            "outstanding_loan": balance['outstandingLoan']
        }
    except Exception as e:
        raise HTTPException(
            status_code=404, detail=f"Account not found: {str(e)}")


@app.get("/accounts", tags=["Accounts"])
async def list_accounts():
    """List all accounts"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        account_ids = loan_manager.get_all_accounts()
        accounts = []
        for account_id in account_ids:
            account = loan_manager.get_account(account_id)
            accounts.append(AccountResponse(
                address=account['address'],
                account_id=account['accountId'],
                balance=account['balance'],
                line_of_credit=account['lineOfCredit'],
                outstanding_loan=account['outstandingLoan'],
                region=account['region'],
                active=account['active']
            ))
        return accounts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Loan endpoints
@app.post("/loans", tags=["Loans"])
async def create_loan(loan: LoanRequest):
    """Issue a loan"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        # Validate account exists and get details
        account = loan_manager.get_account(loan.account_id)
        
        # Check if loan amount exceeds line of credit
        available_credit = account['lineOfCredit'] - account['outstandingLoan']
        if loan.loan_amount > available_credit:
            raise HTTPException(
                status_code=400, 
                detail=f"Loan amount ({loan.loan_amount}K) exceeds available credit ({available_credit}K). Line of credit: {account['lineOfCredit']}K, Outstanding loan: {account['outstandingLoan']}K"
            )
        
        # Validate entity exists and has sufficient funds
        entity_balance = loan_manager.get_entity_balance(loan.source_entity_id)
        if loan.loan_amount > entity_balance['available']:
            raise HTTPException(
                status_code=400,
                detail=f"Entity has insufficient funds. Requested: {loan.loan_amount}K, Available: {entity_balance['available']}K, Total: {entity_balance['total']}K"
            )
        
        # Proceed with loan
        tx_hash, tx_id = loan_manager.give_loan(
            loan.account_id,
            loan.loan_amount,
            loan.source_entity_id
        )
        return {
            "status": "success",
            "transaction_hash": tx_hash,
            "transaction_id": tx_id,
            "account_id": loan.account_id,
            "loan_amount": loan.loan_amount,
            "message": f"Loan of {loan.loan_amount}K issued to account {loan.account_id}"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/loans/repay", tags=["Loans"])
async def repay_loan(repayment: LoanRepayment):
    """Repay a loan"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        tx_hash, tx_id = loan_manager.repay_loan(
            repayment.account_id,
            repayment.repayment_amount,
            repayment.target_entity_id
        )
        return {
            "status": "success",
            "transaction_hash": tx_hash,
            "transaction_id": tx_id,
            "account_id": repayment.account_id,
            "repayment_amount": repayment.repayment_amount,
            "message": f"Repayment of {repayment.repayment_amount}K received from account {repayment.account_id}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Transaction endpoints
@app.get("/transactions/{transaction_id}", response_model=TransactionResponse, tags=["Transactions"])
async def get_transaction(transaction_id: int):
    """Get transaction details"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        tx = loan_manager.get_transaction(transaction_id)
        return TransactionResponse(
            transaction_id=tx['transactionId'],
            from_account=tx['fromAccount'],
            to_account=tx['toAccount'],
            amount=tx['amount'],
            transaction_type=tx['transactionType'],
            timestamp=tx['timestamp'],
            completed=tx['completed']
        )
    except Exception as e:
        raise HTTPException(
            status_code=404, detail=f"Transaction not found: {str(e)}")


@app.get("/transactions/count", tags=["Transactions"])
async def get_transaction_count():
    """Get total transaction count"""
    if not loan_manager:
        raise HTTPException(
            status_code=500, detail="Loan manager not initialized")

    try:
        count = loan_manager.get_transaction_count()
        return {
            "total_transactions": count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "name": "LoanManager API",
        "version": "1.0.0",
        "description": "Multi-region entity and loan management system",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
