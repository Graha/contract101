"""
Complete demo script for LoanManager system
Executes all required scenario:
1. Create entities with regions and funds
2. Create accounts with credit limits
3. Issue loans
4. Check balances
5. Repay loans
6. Check final balances
"""

import os
import time
import json
from dotenv import load_dotenv
from web3_integration import LoanManagerClient

load_dotenv()


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"{title:^60}")
    print(f"{'='*60}\n")


def run_demo():
    """Run the complete loan system demo"""

    # Initialize client
    RPC_URL = os.getenv("RPC_URL", "http://127.0.0.1:8545")
    CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
    PRIVATE_KEY = os.getenv("PRIVATE_KEY")

    if not CONTRACT_ADDRESS:
        raise ValueError("CONTRACT_ADDRESS environment variable not set")

    print(f"Connecting to Loan Manager at {CONTRACT_ADDRESS}")
    print(f"Network: {RPC_URL}\n")

    client = LoanManagerClient(
        contract_address=CONTRACT_ADDRESS,
        rpc_url=RPC_URL,
        private_key=PRIVATE_KEY
    )

    # Step 1: Create Entities
    print_section("STEP 1: CREATE ENTITIES")

    print("Creating Entity A with Region1 and fund 100K...")
    tx_hash = client.create_entity("EntityA_Region1", "Region1", 100)
    print(f"✓ Entity A Region1 created")
    print(f"  Transaction: {tx_hash}\n")

    print("Creating Entity A with Region2 and fund 200K...")
    tx_hash = client.create_entity("EntityA_Region2", "Region2", 200)
    print(f"✓ Entity A Region2 created")
    print(f"  Transaction: {tx_hash}\n")

    # Verify entities
    entity_r1 = client.get_entity("EntityA_Region1")
    entity_r2 = client.get_entity("EntityA_Region2")
    print("Entity Summary:")
    print(
        f"  EntityA_Region1: {entity_r1['totalFunds']:.0f} tokens, Active: {entity_r1['active']}")
    print(
        f"  EntityA_Region2: {entity_r2['totalFunds']:.0f} tokens, Active: {entity_r2['active']}\n")

    # Step 2: Create Accounts
    print_section("STEP 2: CREATE ACCOUNTS")

    accounts_to_create = [
        ("A_R1_1", "EntityA_Region1", 10, "Region1"),
        ("A_R1_2", "EntityA_Region1", 10, "Region1"),
        ("A_R2_1", "EntityA_Region2", 5, "Region2"),
        ("A_R2_2", "EntityA_Region2", 5, "Region2"),
    ]

    for account_id, entity_id, credit, region in accounts_to_create:
        print(
            f"Creating account {account_id} under {entity_id} with {credit}K credit...")
        tx_hash = client.create_account(account_id, entity_id, credit)
        print(f"✓ Account {account_id} created in {region}")
        print(f"  Transaction: {tx_hash}\n")

    # Verify accounts
    print("Account Summary:")
    for account_id, _, _, _ in accounts_to_create:
        account = client.get_account(account_id)
        print(f"  {account_id}: Balance: {account['balance']:.0f}, Credit: {account['lineOfCredit']:.0f}, "
              f"Outstanding: {account['outstandingLoan']:.0f}")
    print()

    # Step 3: Issue Loans
    print_section("STEP 3: ISSUE LOANS")

    loans = [
        ("A_R1_1", 7, "EntityA_Region1", "TX #1"),
        ("A_R1_2", 2, "EntityA_Region1", "TX #2"),
        ("A_R2_1", 1, "EntityA_Region2", "TX #3"),
    ]

    for account_id, amount, entity_id, label in loans:
        print(f"{label}: Issuing {amount}K loan to {account_id} from {entity_id}...")
        tx_hash, tx_id = client.give_loan(account_id, amount, entity_id)
        print(f"✓ Loan issued")
        print(f"  Transaction Hash: {tx_hash}")
        print(f"  Transaction ID: {tx_id}\n")

    # Step 4: Display Balances After Loans
    print_section("STEP 4: DISPLAY BALANCES AFTER LOANS")

    print("Entity Balances:")
    balance_r1 = client.get_entity_balance("EntityA_Region1")
    balance_r2 = client.get_entity_balance("EntityA_Region2")
    print(
        f"  EntityA_Region1: Available: {balance_r1['available']:.0f}K, Total: {balance_r1['total']:.0f}K")
    print(
        f"  EntityA_Region2: Available: {balance_r2['available']:.0f}K, Total: {balance_r2['total']:.0f}K\n")

    print("Account Balances:")
    for account_id, _, _, _ in accounts_to_create:
        balance = client.get_account_balance(account_id)
        print(
            f"  {account_id}: Balance: {balance['balance']:.0f}K, Outstanding: {balance['outstandingLoan']:.0f}K")
    print()

    # Step 5: Repay Loans
    print_section("STEP 5: REPAY LOANS")

    repayments = [
        ("A_R1_2", 2, "EntityA_Region1", "TX #4"),
        ("A_R2_1", 1, "EntityA_Region2", "TX #5"),
    ]

    for account_id, amount, entity_id, label in repayments:
        print(f"{label}: {account_id} repays {amount}K to {entity_id}...")
        tx_hash, tx_id = client.repay_loan(account_id, amount, entity_id)
        print(f"✓ Repayment processed")
        print(f"  Transaction Hash: {tx_hash}")
        print(f"  Transaction ID: {tx_id}\n")

    # Step 6: Display Final Balances
    print_section("STEP 6: DISPLAY FINAL BALANCES")

    print("Entity Balances (Final):")
    balance_r1 = client.get_entity_balance("EntityA_Region1")
    balance_r2 = client.get_entity_balance("EntityA_Region2")
    print(
        f"  EntityA_Region1: Available: {balance_r1['available']:.0f}K, Total: {balance_r1['total']:.0f}K")
    print(
        f"  EntityA_Region2: Available: {balance_r2['available']:.0f}K, Total: {balance_r2['total']:.0f}K\n")

    print("Account Balances (Final):")
    for account_id, _, _, _ in accounts_to_create:
        balance = client.get_account_balance(account_id)
        print(
            f"  {account_id}: Balance: {balance['balance']:.0f}K, Outstanding: {balance['outstandingLoan']:.0f}K")
    print()

    # Step 7: Transaction Summary
    print_section("STEP 7: TRANSACTION SUMMARY")

    total_txs = client.get_transaction_count()
    print(f"Total Transactions: {total_txs}\n")

    print("Transaction Details:")
    for tx_id in range(1, total_txs + 1):
        tx = client.get_transaction(tx_id)
        print(f"  TX #{tx_id}: {tx['transactionType'].upper()}")
        print(f"    From: {tx['fromAccount']} → To: {tx['toAccount']}")
        print(f"    Amount: {tx['amount']:.0f}K")
        print(f"    Timestamp: {tx['timestamp']}")
        print(f"    Completed: {tx['completed']}\n")

    # Summary Report
    print_section("SUMMARY REPORT")

    all_entities = client.get_all_entities()
    all_accounts = client.get_all_accounts()

    print(f"Total Entities: {len(all_entities)}")
    print(f"Total Accounts: {len(all_accounts)}")
    print(f"Total Transactions: {total_txs}\n")

    # Calculate totals
    total_issued = sum([7, 2, 1])
    total_repaid = sum([2, 1])
    total_outstanding = total_issued - total_repaid

    print("Loan Summary:")
    print(f"  Total Loans Issued: {total_issued}K")
    print(f"  Total Loans Repaid: {total_repaid}K")
    print(f"  Total Outstanding: {total_outstanding}K")
    print()

    print("✓ Demo completed successfully!")


if __name__ == "__main__":
    try:
        run_demo()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
