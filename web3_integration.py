"""
Web3.py integration for LoanManager smart contract
Provides Python interface to interact with the smart contract
"""
import json
import os
from typing import Dict, Tuple, Optional
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()


class LoanManagerClient:
    def __init__(self, contract_address: str, rpc_url: str, private_key: Optional[str] = None):
        """
        Initialize LoanManager client

        Args:
            contract_address: Address of deployed LoanManager contract
            rpc_url: RPC endpoint URL (Anvil or Besu)
            private_key: Private key for signing transactions (optional)
        """
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))

        if not self.w3.is_connected():
            raise ConnectionError(f"Unable to connect to {rpc_url}")

        # Load contract ABI
        abi_path = os.path.join(os.path.dirname(
            __file__), "artifacts/contracts/LoanManager.sol/LoanManager.json")
        with open(abi_path, 'r') as f:
            contract_json = json.load(f)
            self.contract_abi = contract_json['abi']

        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=self.contract_abi
        )

        self.account = None
        if private_key:
            self.account = self.w3.eth.account.from_key(private_key)

    def get_gas_price(self) -> int:
        """Get current gas price"""
        return self.w3.eth.gas_price

    def create_entity(self, entity_id: str, region: str, fund_amount: int) -> str:
        """
        Create a new entity

        Args:
            entity_id: Unique entity identifier
            region: Region name (e.g., "Region1", "Region2")
            fund_amount: Initial funding amount in tokens

        Returns:
            Transaction hash
        """
        if not self.account:
            raise ValueError(
                "Account not initialized. Provide private_key during initialization.")

        function = self.contract.functions.createEntity(
            entity_id, region, fund_amount)
        tx_hash = self._send_transaction(function)
        return tx_hash

    def create_account(self, account_id: str, entity_id: str, line_of_credit: int) -> str:
        """
        Create a new account under an entity

        Args:
            account_id: Unique account identifier
            entity_id: Parent entity ID
            line_of_credit: Credit limit for this account

        Returns:
            Transaction hash
        """
        if not self.account:
            raise ValueError(
                "Account not initialized. Provide private_key during initialization.")

        function = self.contract.functions.createAccount(
            account_id, entity_id, line_of_credit)
        tx_hash = self._send_transaction(function)
        return tx_hash

    def give_loan(self, account_id: str, loan_amount: int, source_entity_id: str) -> Tuple[str, int]:
        """
        Issue a loan to an account

        Args:
            account_id: Target account ID
            loan_amount: Loan amount in tokens
            source_entity_id: Entity providing the loan

        Returns:
            Tuple of (transaction_hash, transaction_id)
        """
        if not self.account:
            raise ValueError(
                "Account not initialized. Provide private_key during initialization.")

        function = self.contract.functions.giveLoan(
            account_id, loan_amount, source_entity_id)
        tx_hash = self._send_transaction(function)

        # Get transaction ID from the receipt
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

        # Decode logs to get transaction ID
        logs = self.contract.events.LoanGiven().process_receipt(receipt)
        if logs:
            tx_id = logs[0]['args']['transactionId']
            return tx_hash, tx_id

        return tx_hash, None

    def repay_loan(self, account_id: str, repayment_amount: int, target_entity_id: str) -> Tuple[str, int]:
        """
        Repay a loan

        Args:
            account_id: Account repaying the loan
            repayment_amount: Repayment amount in tokens
            target_entity_id: Entity receiving the repayment

        Returns:
            Tuple of (transaction_hash, transaction_id)
        """
        if not self.account:
            raise ValueError(
                "Account not initialized. Provide private_key during initialization.")

        function = self.contract.functions.repayLoan(
            account_id, repayment_amount, target_entity_id)
        tx_hash = self._send_transaction(function)

        # Get transaction ID from the receipt
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

        # Decode logs to get transaction ID
        logs = self.contract.events.LoanRepaid().process_receipt(receipt)
        if logs:
            tx_id = logs[0]['args']['transactionId']
            return tx_hash, tx_id

        return tx_hash, None

    def get_entity(self, entity_id: str) -> Dict:
        """Get entity details"""
        result = self.contract.functions.getEntity(entity_id).call()
        return {
            'address': result[0],
            'entityId': result[1],
            'totalFunds': self._convert_wei(result[2]),
            'totalLoaned': self._convert_wei(result[3]),
            'region': result[4],
            'active': result[5]
        }

    def get_account(self, account_id: str) -> Dict:
        """Get account details"""
        result = self.contract.functions.getAccount(account_id).call()
        return {
            'address': result[0],
            'accountId': result[1],
            'balance': self._convert_wei(result[2]),
            'lineOfCredit': self._convert_wei(result[3]),
            'outstandingLoan': self._convert_wei(result[4]),
            'region': result[5],
            'active': result[6]
        }

    def get_entity_balance(self, entity_id: str) -> Dict:
        """Get available and total balance for an entity"""
        available, total = self.contract.functions.getEntityBalance(
            entity_id).call()
        return {
            'available': self._convert_wei(available),
            'total': self._convert_wei(total)
        }

    def get_account_balance(self, account_id: str) -> Dict:
        """Get balance and outstanding loan for an account"""
        balance, outstanding = self.contract.functions.getAccountBalance(
            account_id).call()
        return {
            'balance': self._convert_wei(balance),
            'outstandingLoan': self._convert_wei(outstanding)
        }

    def get_transaction(self, transaction_id: int) -> Dict:
        """Get transaction details"""
        result = self.contract.functions.getTransaction(transaction_id).call()
        return {
            'transactionId': result[0],
            'fromAccount': result[1],
            'toAccount': result[2],
            'amount': self._convert_wei(result[3]),
            'transactionType': result[4],
            'timestamp': result[5],
            'completed': result[6]
        }

    def get_all_entities(self) -> list:
        """Get list of all entity IDs"""
        return self.contract.functions.getAllEntities().call()

    def get_all_accounts(self) -> list:
        """Get list of all account IDs"""
        return self.contract.functions.getAllAccounts().call()

    def get_transaction_count(self) -> int:
        """Get total number of transactions"""
        return self.contract.functions.getTransactionCount().call()

    def _send_transaction(self, function):
        """Send a transaction and return hash"""
        # Estimate gas
        try:
            gas_estimate = function.estimate_gas(
                {'from': self.account.address})
        except Exception as e:
            print(f"Gas estimation error: {e}")
            gas_estimate = 300000

        # Build transaction
        tx = function.build_transaction({
            'from': self.account.address,
            'gas': int(gas_estimate * 1.2),
            'gasPrice': self.get_gas_price(),
            'nonce': self.w3.eth.get_transaction_count(self.account.address),
        })

        # Sign transaction
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)

        # Send transaction
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)

        # Wait for receipt
        self.w3.eth.wait_for_transaction_receipt(tx_hash)

        return tx_hash.hex()

    @staticmethod
    def _convert_wei(amount: int) -> float:
        """Convert wei to decimal"""
        return amount / 10 ** 18
