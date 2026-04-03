// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title LoanManager
 * @dev Multi-region entity and loan management system
 */
contract LoanManager {
    
    // Constants
    uint256 constant DECIMALS = 18;
    
    // Data structures
    struct Account {
        address accountAddress;
        string accountId;
        uint256 balance;
        uint256 lineOfCredit;
        uint256 outstandingLoan;
        string region;
        bool active;
    }
    
    struct Entity {
        address entityAddress;
        string entityId;
        uint256 totalFunds;
        uint256 totalLoaned;
        string region;
        bool active;
    }
    
    struct Transaction {
        uint256 transactionId;
        string fromAccount;
        string toAccount;
        uint256 amount;
        string transactionType; // "loan" or "repayment"
        uint256 timestamp;
        bool completed;
    }
    
    // State variables
    mapping(string => Entity) public entities;
    mapping(string => Account) public accounts;
    mapping(uint256 => Transaction) public transactions;
    
    string[] public entityIds;
    string[] public accountIds;
    uint256 public transactionCounter;
    
    // Events
    event EntityCreated(string indexed entityId, string region, uint256 funds);
    event AccountCreated(string indexed accountId, string entityId, uint256 lineOfCredit);
    event LoanGiven(string indexed accountId, uint256 amount, uint256 transactionId);
    event LoanRepaid(string indexed accountId, uint256 amount, uint256 transactionId);
    event BalanceUpdated(string indexed entityId, uint256 newBalance);
    
    // Entity Management
    function createEntity(
        string memory _entityId,
        string memory _region,
        uint256 _fundAmount
    ) public returns (bool) {
        require(bytes(entities[_entityId].entityId).length == 0, "Entity already exists");
        require(_fundAmount > 0, "Fund amount must be greater than 0");
        
        entities[_entityId] = Entity({
            entityAddress: msg.sender,
            entityId: _entityId,
            totalFunds: _fundAmount * 10 ** DECIMALS,
            totalLoaned: 0,
            region: _region,
            active: true
        });
        
        entityIds.push(_entityId);
        
        emit EntityCreated(_entityId, _region, _fundAmount * 10 ** DECIMALS);
        return true;
    }
    
    // Account Management
    function createAccount(
        string memory _accountId,
        string memory _entityId,
        uint256 _lineOfCredit
    ) public returns (bool) {
        require(bytes(accounts[_accountId].accountId).length == 0, "Account already exists");
        require(bytes(entities[_entityId].entityId).length != 0, "Entity does not exist");
        require(entities[_entityId].active, "Entity is not active");
        require(_lineOfCredit > 0, "Line of credit must be greater than 0");
        
        accounts[_accountId] = Account({
            accountAddress: msg.sender,
            accountId: _accountId,
            balance: 0,
            lineOfCredit: _lineOfCredit * 10 ** DECIMALS,
            outstandingLoan: 0,
            region: entities[_entityId].region,
            active: true
        });
        
        accountIds.push(_accountId);
        
        emit AccountCreated(_accountId, _entityId, _lineOfCredit * 10 ** DECIMALS);
        return true;
    }
    
    // Loan Operations
    function giveLoan(
        string memory _accountId,
        uint256 _loanAmount,
        string memory _sourceEntityId
    ) public returns (uint256) {
        require(bytes(accounts[_accountId].accountId).length != 0, "Account does not exist");
        require(bytes(entities[_sourceEntityId].entityId).length != 0, "Source entity does not exist");
        require(accounts[_accountId].active, "Account is not active");
        require(entities[_sourceEntityId].active, "Entity is not active");
        
        uint256 loanInWei = _loanAmount * 10 ** DECIMALS;
        
        // Check line of credit
        require(
            accounts[_accountId].outstandingLoan + loanInWei <= accounts[_accountId].lineOfCredit,
            "Loan exceeds line of credit"
        );
        
        // Check entity has sufficient funds
        uint256 availableFunds = entities[_sourceEntityId].totalFunds - entities[_sourceEntityId].totalLoaned;
        require(availableFunds >= loanInWei, "Entity has insufficient funds");
        
        // Update account
        accounts[_accountId].balance += loanInWei;
        accounts[_accountId].outstandingLoan += loanInWei;
        
        // Update entity
        entities[_sourceEntityId].totalLoaned += loanInWei;
        
        // Record transaction
        transactionCounter++;
        transactions[transactionCounter] = Transaction({
            transactionId: transactionCounter,
            fromAccount: _sourceEntityId,
            toAccount: _accountId,
            amount: loanInWei,
            transactionType: "loan",
            timestamp: block.timestamp,
            completed: true
        });
        
        emit LoanGiven(_accountId, loanInWei, transactionCounter);
        return transactionCounter;
    }
    
    // Loan Repayment
    function repayLoan(
        string memory _accountId,
        uint256 _repaymentAmount,
        string memory _targetEntityId
    ) public returns (uint256) {
        require(bytes(accounts[_accountId].accountId).length != 0, "Account does not exist");
        require(bytes(entities[_targetEntityId].entityId).length != 0, "Target entity does not exist");
        require(accounts[_accountId].active, "Account is not active");
        
        uint256 repaymentInWei = _repaymentAmount * 10 ** DECIMALS;
        
        // Check account has sufficient balance
        require(accounts[_accountId].balance >= repaymentInWei, "Insufficient balance for repayment");
        require(accounts[_accountId].outstandingLoan >= repaymentInWei, "Repayment exceeds outstanding loan");
        
        // Update account
        accounts[_accountId].balance -= repaymentInWei;
        accounts[_accountId].outstandingLoan -= repaymentInWei;
        
        // Update entity
        entities[_targetEntityId].totalLoaned -= repaymentInWei;
        
        // Record transaction
        transactionCounter++;
        transactions[transactionCounter] = Transaction({
            transactionId: transactionCounter,
            fromAccount: _accountId,
            toAccount: _targetEntityId,
            amount: repaymentInWei,
            transactionType: "repayment",
            timestamp: block.timestamp,
            completed: true
        });
        
        emit LoanRepaid(_accountId, repaymentInWei, transactionCounter);
        return transactionCounter;
    }
    
    // Query functions
    function getEntity(string memory _entityId) public view returns (Entity memory) {
        return entities[_entityId];
    }
    
    function getAccount(string memory _accountId) public view returns (Account memory) {
        return accounts[_accountId];
    }
    
    function getTransaction(uint256 _transactionId) public view returns (Transaction memory) {
        return transactions[_transactionId];
    }
    
    function getEntityBalance(string memory _entityId) public view returns (uint256 available, uint256 total) {
        Entity memory entity = entities[_entityId];
        return (entity.totalFunds - entity.totalLoaned, entity.totalFunds);
    }
    
    function getAccountBalance(string memory _accountId) public view returns (uint256 balance, uint256 outstandingLoan) {
        Account memory account = accounts[_accountId];
        return (account.balance, account.outstandingLoan);
    }
    
    function getAllEntities() public view returns (string[] memory) {
        return entityIds;
    }
    
    function getAllAccounts() public view returns (string[] memory) {
        return accountIds;
    }
    
    function getTransactionCount() public view returns (uint256) {
        return transactionCounter;
    }
}
