# Enterprise Banking Platform on Hyperledger Besu
## Technical Architecture Design Document

**Document Version:** 1.0
**Date:** April 3, 2026
**Author:** Director of Engineering / Enterprise Architect
**Classification:** Internal — Architecture Review

---

# Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Principles](#architecture-principles)
3. [Technology Stack Justification](#technology-stack-justification)
4. [MVP Architecture](#mvp-architecture)
5. [Future-State Architecture](#future-state-architecture)
6. [Smart Contract Architecture](#smart-contract-architecture)
7. [Backend Layer Design](#backend-layer-design)
8. [Data Storage Strategy](#data-storage-strategy)
9. [Security Architecture](#security-architecture)
10. [Compliance & Auditability](#compliance--auditability)
11. [Scalability Patterns](#scalability-patterns)
12. [MVP vs Future-State Comparison](#mvp-vs-future-state-comparison)
13. [Mermaid Diagrams](#mermaid-diagrams)
14. [Deployment Strategy](#deployment-strategy)
15. [Risk Register](#risk-register)

---

# 1. Executive Summary

This document defines the end-to-end technical architecture for a **blockchain-enabled enterprise banking platform** built on **Hyperledger Besu**, utilizing **Solidity smart contracts** for financial state management, a **Python/Node.js microservices backend**, and a hybrid **on-chain/off-chain data strategy**.

The platform supports:
- Core bank and account management
- Loan origination and lifecycle management
- Assigned lines of credit
- Regulatory compliance, audit trails, and PII segregation

The architecture is delivered in two phases:
- **MVP:** Functional core with essential smart contracts, REST APIs, and basic security
- **Future-State:** Multi-tenant, AI-enhanced, externally integrated, highly available enterprise platform

---

# 2. Architecture Principles

| Principle | Description |
|---|---|
| **Separation of Concerns** | Financial logic on-chain; PII and analytics off-chain |
| **Defense in Depth** | Multiple security layers: network, application, contract, key management |
| **Immutability by Design** | All financial state transitions recorded on-chain with deterministic replay |
| **Modularity** | Contracts and services are independently upgradeable |
| **Compliance First** | Audit trails, data privacy, and regulatory reporting built-in from day one |
| **Fail-Safe Defaults** | Circuit breakers, pausing mechanisms, and role-based access at every layer |
| **Horizontal Scalability** | Stateless backend services, event-driven architecture, distributed caching |

---

# 3. Technology Stack Justification

## 3.1 Blockchain Layer

| Technology | Role | Justification |
|---|---|---|
| **Hyperledger Besu** | Enterprise Ethereum node | EVM-compatible, permissioned network, IBFT 2.0/QBFT consensus, privacy groups, enterprise support |
| **Solidity ^0.8.x** | Smart contract language | Native EVM, overflow protection built-in (0.8+), mature tooling |
| **Foundry (Forge/Cast/Anvil)** | Contract dev, test, simulation | Blazing-fast tests, fuzz testing, invariant testing, Solidity-native scripting |
| **Hardhat** | Deployment orchestration, integration | Plugin ecosystem, task automation, network management, TypeScript support |
| **OpenZeppelin Contracts** | Security primitives | Battle-tested RBAC, upgradeable proxies, ERC standards |
| **OpenZeppelin Upgrades Plugin** | Proxy pattern management | UUPS/Transparent proxy support, storage collision detection |

## 3.2 Backend Layer

| Technology | Role | Justification |
|---|---|---|
| **Python (FastAPI)** | Core API services | Async support, Pydantic validation, OpenAPI auto-generation, Web3.py integration |
| **Node.js (NestJS)** | Event listener services | Superior event-loop for blockchain event streaming, ethers.js ecosystem |
| **Web3.py / ethers.js** | Blockchain RPC interaction | Industry-standard libraries for EVM interaction |
| **Celery + Redis** | Async task queue | Transaction submission, retry logic, background processing |
| **PostgreSQL** | Off-chain relational store | ACID compliance, JSON support, audit log partitioning |
| **MongoDB** | Document store for analytics | Flexible schema for transaction analytics, reporting |
| **Redis** | Caching, session, pub/sub | Low-latency account state caching, event broadcasting |
| **Apache Kafka** | Event streaming | High-throughput event bus for inter-service communication |

## 3.3 Infrastructure Layer

| Technology | Role | Justification |
|---|---|---|
| **Kubernetes (K8s)** | Container orchestration | Horizontal scaling, self-healing, rolling deployments |
| **HashiCorp Vault** | Key management, secrets | HSM integration, dynamic secrets, audit logging |
| **Nginx / Kong** | API Gateway | Rate limiting, JWT validation, routing |
| **Prometheus + Grafana** | Monitoring | Metrics collection, alerting, dashboards |
| **ELK Stack** | Log aggregation | Centralized logging, compliance audit trails |
| **Terraform** | Infrastructure as Code | Reproducible, version-controlled infrastructure |

---

# 4. MVP Architecture

## 4.1 MVP Scope Definition

The MVP delivers a **functional banking platform** with the following capabilities:

### In Scope (MVP)
- ✅ Bank registration and account creation
- ✅ Account balance management (deposit, withdraw, transfer)
- ✅ Loan origination and lifecycle (create, fund, repay, close)
- ✅ Line of credit assignment and drawdown
- ✅ Role-based access control (Admin, Banker, Borrower, Auditor)
- ✅ REST API layer with JWT authentication
- ✅ Off-chain PII storage with on-chain reference hashes
- ✅ Basic audit trail
- ✅ Foundry test suite (unit + integration)
- ✅ Hardhat deployment scripts

### Out of Scope (MVP → Future)
- ❌ Risk scoring engine
- ❌ Multi-tenant architecture
- ❌ External KYC/AML integration
- ❌ Payment rail integration
- ❌ Advanced analytics and reporting
- ❌ Cross-chain interoperability

## 4.2 MVP Component Breakdown

```
MVP Platform Components
├── Blockchain Layer
│   ├── Hyperledger Besu Node (Single validator cluster - 4 nodes IBFT 2.0)
│   ├── Smart Contracts
│   │   ├── BankRegistry.sol
│   │   ├── AccountManager.sol
│   │   ├── LoanManager.sol
│   │   ├── CreditLineManager.sol
│   │   ├── AccessControl.sol (RBAC)
│   │   └── ProxyAdmin.sol (UUPS Upgradeable)
│   └── Contract Deployment (Hardhat)
│
├── Backend Layer
│   ├── API Gateway (Kong/Nginx)
│   ├── Core Banking Service (FastAPI/Python)
│   ├── Blockchain Listener Service (Node.js/NestJS)
│   ├── Transaction Service (FastAPI + Celery)
│   └── Auth Service (FastAPI + JWT)
│
├── Data Layer
│   ├── PostgreSQL (accounts, loans, PII, audit)
│   ├── Redis (session cache, nonce management)
│   └── On-chain state (balances, loan state, credit lines)
│
└── Infrastructure
    ├── Docker Compose (MVP deployment)
    ├── HashiCorp Vault (key management)
    └── Basic monitoring (Prometheus + Grafana)
```

---

# 5. Future-State Architecture

## 5.1 Future-State Scope

### Additional Capabilities
- ✅ Multi-tenant banking (multiple banks on shared infrastructure)
- ✅ AI/ML risk scoring engine
- ✅ Dynamic credit line adjustment
- ✅ Automated settlement engine
- ✅ KYC/AML provider integration (Jumio, Onfido)
- ✅ Payment rail integration (SWIFT, ACH, SEPA)
- ✅ Advanced regulatory reporting (Basel III, IFRS 9)
- ✅ Cross-bank settlement via smart contracts
- ✅ Privacy groups (Hyperledger Besu Tessera)
- ✅ Horizontal auto-scaling (K8s HPA)
- ✅ Multi-region deployment
- ✅ Event-driven CQRS architecture
- ✅ GraphQL API layer
- ✅ Real-time analytics dashboard

## 5.2 Future-State Component Breakdown

```
Future-State Platform Components
├── Blockchain Layer
│   ├── Hyperledger Besu Cluster (Multi-region, QBFT consensus)
│   ├── Tessera (Private transaction manager)
│   ├── Smart Contracts (Extended)
│   │   ├── All MVP contracts (upgraded)
│   │   ├── MultiTenantRegistry.sol
│   │   ├── SettlementEngine.sol
│   │   ├── RiskScoreOracle.sol
│   │   ├── ComplianceRegistry.sol
│   │   └── CrossBankBridge.sol
│   └── Chainlink Oracle Integration (external data feeds)
│
├── Backend Layer (Microservices on K8s)
│   ├── API Gateway (Kong with plugins)
│   ├── GraphQL Federation Gateway
│   ├── Core Banking Service (scaled)
│   ├── Loan Origination Service
│   ├── Risk Scoring Service (Python + ML models)
│   ├── Settlement Service
│   ├── KYC/AML Integration Service
│   ├── Payment Rail Service
│   ├── Notification Service
│   ├── Reporting Service
│   ├── Blockchain Listener Service (scaled)
│   └── Analytics Service
│
├── Data Layer
│   ├── PostgreSQL (sharded, read replicas)
│   ├── MongoDB (analytics, document store)
│   ├── Redis Cluster (distributed cache)
│   ├── Apache Kafka (event streaming)
│   ├── Data Warehouse (Snowflake/BigQuery)
│   └── On-chain state (extended)
│
├── AI/ML Layer
│   ├── Risk Scoring Models (credit, fraud)
│   ├── Anomaly Detection
│   ├── Predictive Analytics
│   └── MLflow (model registry)
│
└── Infrastructure
    ├── Kubernetes (multi-region)
    ├── Service Mesh (Istio)
    ├── HashiCorp Vault (enterprise)
    ├── Full observability stack
    └── Terraform (multi-cloud IaC)
```

---

# 6. Smart Contract Architecture

## 6.1 Contract Design Principles

- **UUPS Upgradeable Proxy Pattern** — separates logic from storage, gas-efficient upgrades
- **Role-Based Access Control** — OpenZeppelin AccessControl with granular roles
- **Reentrancy Guards** — all state-changing external calls protected
- **Integer Safety** — Solidity 0.8.x built-in overflow/underflow protection
- **Circuit Breaker (Pausable)** — emergency pause capability on all contracts
- **Event Emission** — all state transitions emit events for off-chain indexing

## 6.2 Contract Specifications

### BankRegistry.sol
```solidity
// Manages bank entity registration
// Roles: SUPER_ADMIN, BANK_ADMIN
// Key functions:
//   - registerBank(bytes32 bankId, bytes32 metadataHash)
//   - deactivateBank(bytes32 bankId)
//   - getBankStatus(bytes32 bankId)
// Events:
//   - BankRegistered(bytes32 indexed bankId, address indexed admin)
//   - BankDeactivated(bytes32 indexed bankId)
```

### AccountManager.sol
```solidity
// Manages customer accounts
// Roles: BANK_ADMIN, ACCOUNT_MANAGER, AUDITOR
// Key functions:
//   - createAccount(bytes32 accountId, bytes32 bankId, bytes32 customerHash)
//   - deposit(bytes32 accountId, uint256 amount)
//   - withdraw(bytes32 accountId, uint256 amount)
//   - transfer(bytes32 from, bytes32 to, uint256 amount)
//   - getBalance(bytes32 accountId) → uint256
//   - freezeAccount(bytes32 accountId)
// Events:
//   - AccountCreated(bytes32 indexed accountId, bytes32 indexed bankId)
//   - Deposit(bytes32 indexed accountId, uint256 amount, uint256 timestamp)
//   - Withdrawal(bytes32 indexed accountId, uint256 amount, uint256 timestamp)
//   - Transfer(bytes32 indexed from, bytes32 indexed to, uint256 amount)
//   - AccountFrozen(bytes32 indexed accountId)
```

### LoanManager.sol
```solidity
// Manages loan lifecycle
// Roles: LOAN_OFFICER, BANK_ADMIN, BORROWER, AUDITOR
// Key functions:
//   - originateLoan(bytes32 loanId, bytes32 accountId, uint256 principal,
//                   uint256 interestRate, uint256 termMonths)
//   - approveLoan(bytes32 loanId)
//   - disburseLoan(bytes32 loanId)
//   - makeRepayment(bytes32 loanId, uint256 amount)
//   - getLoanState(bytes32 loanId) → LoanState
//   - calculateOutstanding(bytes32 loanId) → uint256
//   - closeLoan(bytes32 loanId)
//   - defaultLoan(bytes32 loanId)
// Loan States: PENDING → APPROVED → ACTIVE → REPAYING → CLOSED | DEFAULTED
// Events:
//   - LoanOriginated(bytes32 indexed loanId, bytes32 indexed accountId, uint256 principal)
//   - LoanApproved(bytes32 indexed loanId, address indexed approver)
//   - LoanDisbursed(bytes32 indexed loanId, uint256 amount, uint256 timestamp)
//   - RepaymentMade(bytes32 indexed loanId, uint256 amount, uint256 outstanding)
//   - LoanClosed(bytes32 indexed loanId, uint256 timestamp)
//   - LoanDefaulted(bytes32 indexed loanId, uint256 outstanding)
```

### CreditLineManager.sol
```solidity
// Manages revolving lines of credit
// Roles: CREDIT_OFFICER, BANK_ADMIN, BORROWER, AUDITOR
// Key functions:
//   - assignCreditLine(bytes32 creditLineId, bytes32 accountId,
//                      uint256 limit, uint256 interestRate)
//   - drawdown(bytes32 creditLineId, uint256 amount)
//   - repay(bytes32 creditLineId, uint256 amount)
//   - adjustLimit(bytes32 creditLineId, uint256 newLimit)
//   - getAvailableCredit(bytes32 creditLineId) → uint256
//   - getUtilization(bytes32 creditLineId) → uint256
//   - suspendCreditLine(bytes32 creditLineId)
// Events:
//   - CreditLineAssigned(bytes32 indexed creditLineId, bytes32 indexed accountId, uint256 limit)
//   - Drawdown(bytes32 indexed creditLineId, uint256 amount, uint256 utilized)
//   - CreditRepayment(bytes32 indexed creditLineId, uint256 amount, uint256 remaining)
//   - LimitAdjusted(bytes32 indexed creditLineId, uint256 oldLimit, uint256 newLimit)
```

### AccessControl.sol (Extended from OZ)
```solidity
// Roles defined:
bytes32 public constant SUPER_ADMIN_ROLE = keccak256("SUPER_ADMIN_ROLE");
bytes32 public constant BANK_ADMIN_ROLE = keccak256("BANK_ADMIN_ROLE");
bytes32 public constant LOAN_OFFICER_ROLE = keccak256("LOAN_OFFICER_ROLE");
bytes32 public constant CREDIT_OFFICER_ROLE = keccak256("CREDIT_OFFICER_ROLE");
bytes32 public constant ACCOUNT_MANAGER_ROLE = keccak256("ACCOUNT_MANAGER_ROLE");
bytes32 public constant BORROWER_ROLE = keccak256("BORROWER_ROLE");
bytes32 public constant AUDITOR_ROLE = keccak256("AUDITOR_ROLE");
bytes32 public constant COMPLIANCE_ROLE = keccak256("COMPLIANCE_ROLE");
```

## 6.3 Foundry Test Strategy

```
test/
├── unit/
│   ├── BankRegistry.t.sol
│   ├── AccountManager.t.sol
│   ├── LoanManager.t.sol
│   └── CreditLineManager.t.sol
├── integration/
│   ├── LoanLifecycle.t.sol
│   ├── CreditLineLifecycle.t.sol
│   └── CrossContractInteraction.t.sol
├── fuzz/
│   ├── FuzzAccountBalances.t.sol
│   ├── FuzzLoanRepayment.t.sol
│   └── FuzzCreditUtilization.t.sol
├── invariant/
│   ├── InvariantTotalSupply.t.sol
│   └── InvariantLoanSolvency.t.sol
└── simulation/
    ├── LoanPortfolioSimulation.t.sol
    └── CreditLineStressTest.t.sol
```

---

# 7. Backend Layer Design

## 7.1 Service Architecture

### Core Banking Service (FastAPI/Python)
```
Responsibilities:
- Account CRUD operations
- Balance queries (cached + on-chain verification)
- Transaction history aggregation
- Bank registration management

Endpoints:
POST   /api/v1/banks
GET    /api/v1/banks/{bankId}
POST   /api/v1/accounts
GET    /api/v1/accounts/{accountId}
GET    /api/v1/accounts/{accountId}/balance
GET    /api/v1/accounts/{accountId}/transactions
POST   /api/v1/accounts/{accountId}/deposit
POST   /api/v1/accounts/{accountId}/withdraw
POST   /api/v1/transfers
```

### Loan Service (FastAPI/Python)
```
Responsibilities:
- Loan origination workflow
- Approval workflow management
- Repayment processing
- Loan state queries

Endpoints:
POST   /api/v1/loans
GET    /api/v1/loans/{loanId}
PUT    /api/v1/loans/{loanId}/approve
PUT    /api/v1/loans/{loanId}/disburse
POST   /api/v1/loans/{loanId}/repayment
GET    /api/v1/loans/{loanId}/schedule
GET    /api/v1/accounts/{accountId}/loans
```

### Credit Line Service (FastAPI/Python)
```
Responsibilities:
- Credit line assignment
- Drawdown processing
- Credit repayment
- Utilization tracking

Endpoints:
POST   /api/v1/credit-lines
GET    /api/v1/credit-lines/{creditLineId}
POST   /api/v1/credit-lines/{creditLineId}/drawdown
POST   /api/v1/credit-lines/{creditLineId}/repay
PUT    /api/v1/credit-lines/{creditLineId}/adjust-limit
GET    /api/v1/credit-lines/{creditLineId}/utilization
```

### Blockchain Listener Service (Node.js/NestJS)
```
Responsibilities:
- Subscribe to contract events via WebSocket RPC
- Parse and index events to PostgreSQL
- Publish events to Kafka topics
- Maintain event cursor for replay

Event Subscriptions:
- AccountCreated → accounts.created topic
- Deposit/Withdrawal → transactions.processed topic
- LoanOriginated → loans.originated topic
- LoanDisbursed → loans.disbursed topic
- RepaymentMade → loans.repayment topic
- CreditLineAssigned → credit.assigned topic
- Drawdown → credit.drawdown topic
```

### Transaction Service (FastAPI + Celery)
```
Responsibilities:
- Transaction submission to Besu
- Nonce management
- Gas estimation and management
- Retry logic with exponential backoff
- Transaction receipt confirmation

Queue Tasks:
- submit_transaction(signed_tx, priority)
- confirm_transaction(tx_hash, required_confirmations)
- retry_failed_transaction(tx_id)
- estimate_gas(contract_call)
```

## 7.2 Transaction Flow (Backend)

```
Client Request
     ↓
API Gateway (Auth + Rate Limit)
     ↓
Service Endpoint (Validate + Authorize)
     ↓
Business Logic (Pre-checks, off-chain state update)
     ↓
Transaction Service (Build + Sign tx via Vault)
     ↓
Celery Queue (Async submission)
     ↓
Besu Node (Submit via JSON-RPC)
     ↓
Blockchain Listener (Event received)
     ↓
Kafka Topic (Event published)
     ↓
Downstream Services (Update read models, notify)
     ↓
Client Webhook / WebSocket notification
```

---

# 8. Data Storage Strategy

## 8.1 On-Chain Data (Hyperledger Besu)

**Stored on-chain (immutable financial state):**

| Data | Contract | Rationale |
|---|---|---|
| Account balances | AccountManager | Financial truth, requires immutability |
| Loan principal, rate, term | LoanManager | Core financial terms, legally binding |
| Loan state machine | LoanManager | State transitions must be auditable |
| Outstanding loan balance | LoanManager | Real-time financial obligation |
| Credit line limit | CreditLineManager | Authorized credit amount |
| Credit utilization | CreditLineManager | Current exposure |
| Repayment records (hash) | LoanManager | Proof of payment |
| Customer hash (keccak256 of PII) | AccountManager | Privacy-preserving identity anchor |
| Bank registration | BankRegistry | Institutional identity |
| Role assignments | AccessControl | Permission state |

## 8.2 Off-Chain Data (PostgreSQL + MongoDB)

**Stored off-chain (PII, analytics, operational):**

| Data | Storage | Rationale |
|---|---|---|
| Customer PII (name, SSN, DOB, address) | PostgreSQL (encrypted) | GDPR/CCPA compliance, right to erasure |
| KYC documents | Encrypted object storage (S3) | Large binary, regulatory requirement |
| Detailed transaction metadata | PostgreSQL | Query performance, reporting |
| Loan application details | PostgreSQL | Underwriting data, not needed on-chain |
| Credit score history | PostgreSQL | Sensitive, mutable, analytical |
| Audit logs | PostgreSQL (append-only) | Compliance, searchable |
| Analytics events | MongoDB | Flexible schema, aggregation |
| Notification preferences | PostgreSQL | Operational |
| API keys and sessions | Redis | Ephemeral, high-performance |

## 8.3 Data Linkage Strategy

```
On-Chain Reference Model:
─────────────────────────
accountId (bytes32) = keccak256(bankId + customerId + timestamp)
customerHash (bytes32) = keccak256(PII_canonical_form + salt)
loanId (bytes32) = keccak256(accountId + loanSequence + timestamp)

Off-Chain Reference Model:
──────────────────────────
accounts table:
  - account_id (matches on-chain bytes32)
  - customer_id (FK to customers)
  - bank_id
  - created_at
  - on_chain_tx_hash (creation tx)

customers table:
  - customer_id (UUID)
  - pii_encrypted (AES-256-GCM)
  - customer_hash (matches on-chain)
  - kyc_status
  - kyc_document_ref

Verification:
  keccak256(customers.pii_canonical) == AccountManager.customerHash(accountId)
```

---

# 9. Security Architecture

## 9.1 Defense-in-Depth Layers

```
Layer 1: Network Security
  - Besu nodes on private VPC, no public RPC exposure
  - TLS 1.3 for all inter-service communication
  - Network policies (K8s) restricting pod-to-pod traffic
  - WAF on API Gateway (OWASP Top 10 protection)

Layer 2: Authentication & Authorization
  - JWT (RS256) with short expiry (15 min) + refresh tokens
  - mTLS for service-to-service communication
  - API key management via Kong
  - OAuth 2.0 / OIDC for external integrations

Layer 3: Smart Contract Security
  - OpenZeppelin AccessControl (role-based)
  - ReentrancyGuard on all fund-moving functions
  - Pausable circuit breaker (SUPER_ADMIN only)
  - Integer overflow: Solidity 0.8.x native protection
  - Checks-Effects-Interactions pattern enforced
  - No delegatecall to untrusted contracts
  - Proxy storage collision checks (OZ Upgrades plugin)
  - Timelock on critical admin operations (48hr delay)

Layer 4: Key Management
  - HashiCorp Vault for all private key storage
  - HSM integration for signing (production)
  - Key rotation policy (90-day cycle)
  - Separate signing keys per service
  - Multi-sig for contract upgrades (3-of-5 Gnosis Safe)

Layer 5: Data Security
  - AES-256-GCM encryption for PII at rest
  - TDE (Transparent Data Encryption) on PostgreSQL
  - Column-level encryption for sensitive fields
  - Vault-managed database credentials (dynamic secrets)
  - S3 server-side encryption for documents

Layer 6: Operational Security
  - Immutable audit logs (append-only PostgreSQL partition)
  - Privileged access management (PAM)
  - Security scanning in CI/CD (Slither, MythX for contracts)
  - Dependency vulnerability scanning (Snyk)
  - Penetration testing (quarterly)
```

## 9.2 Smart Contract Security Checklist

| Vulnerability | Mitigation |
|---|---|
| Reentrancy | ReentrancyGuard + CEI pattern |
| Integer overflow/underflow | Solidity 0.8.x built-in |
| Access control bypass | OpenZeppelin AccessControl + modifiers |
| Front-running | Commit-reveal for sensitive operations |
| Denial of service | Gas limits, pull-over-push pattern |
| Proxy storage collision | OZ Upgrades plugin validation |
| Uninitialized proxies | `_disableInitializers()` in constructors |
| Timestamp manipulation | Block number preferred over timestamp |
| Centralization risk | Multi-sig admin, timelocks |
| Flash loan attacks | Not applicable (permissioned network) |

---

# 10. Compliance & Auditability

## 10.1 Audit Trail Design

```
Audit Event Structure:
{
  "audit_id": "uuid",
  "timestamp": "ISO8601",
  "event_type": "LOAN_APPROVED | ACCOUNT_CREATED | ...",
  "actor_id": "user/service identifier",
  "actor_role": "LOAN_OFFICER",
  "resource_type": "LOAN",
  "resource_id": "bytes32 on-chain ID",
  "action": "APPROVE",
  "before_state": {...},
  "after_state": {...},
  "tx_hash": "0x...",
  "block_number": 12345,
  "ip_address": "x.x.x.x",
  "session_id": "uuid",
  "correlation_id": "uuid"
}

Storage: PostgreSQL append-only partition (no UPDATE/DELETE)
Retention: 7 years (regulatory requirement)
Integrity: SHA-256 chain hash (each record hashes previous)
Export: Automated regulatory report generation
```

## 10.2 Regulatory Reporting Readiness

| Regulation | Mechanism |
|---|---|
| **BSA/AML** | Transaction monitoring events, SAR flag fields |
| **GDPR/CCPA** | PII segregation, right-to-erasure workflow (off-chain only) |
| **SOX** | Immutable audit trails, access logs, change management |
| **Basel III** | Capital adequacy data, exposure calculations |
| **IFRS 9** | Expected credit loss data, staging classification |

## 10.3 Deterministic Financial State Replay

```
Replay Mechanism:
1. All on-chain events are indexed with block number + log index
2. Given any block range, the system can replay all state transitions
3. Off-chain audit log includes tx_hash for every state change
4. Verification: replay contract events → compare to off-chain state
5. Discrepancy detection: automated reconciliation job (hourly)
```

---

# 11. Scalability Patterns

## 11.1 Blockchain Layer Scalability

| Pattern | Implementation |
|---|---|
| **Validator set optimization** | IBFT 2.0 → QBFT (better liveness), 4-7 validators |
| **Block gas limit tuning** | Configured per network load profile |
| **Transaction pool management** | Priority queuing, nonce management service |
| **Archive vs full nodes** | Separate archive nodes for historical queries |
| **RPC load balancing** | Multiple RPC endpoints behind load balancer |

## 11.2 Backend Scalability

| Pattern | Implementation |
|---|---|
| **Horizontal pod autoscaling** | K8s HPA based on CPU/RPS metrics |
| **Stateless services** | All state in PostgreSQL/Redis, not in-memory |
| **CQRS** | Separate read/write models for high-read endpoints |
| **Read replicas** | PostgreSQL streaming replication |
| **Caching strategy** | Redis L1 cache for account balances (TTL: 30s) |
| **Event-driven decoupling** | Kafka for async inter-service communication |
| **Database connection pooling** | PgBouncer for PostgreSQL connection management |
| **Circuit breakers** | Resilience4j / tenacity for service failures |

## 11.3 Performance Targets

| Metric | MVP Target | Future-State Target |
|---|---|---|
| API response time (p99) | < 500ms | < 100ms |
| Transaction throughput | 100 TPS | 1,000+ TPS |
| Block time | 2 seconds | 1 second |
| Event indexing lag | < 5 seconds | < 1 second |
| System availability | 99.9% | 99.99% |
| RTO | 4 hours | 15 minutes |
| RPO | 1 hour | 5 minutes |

---

# 12. MVP vs Future-State Comparison

| Dimension | MVP | Future-State |
|---|---|---|
| **Deployment** | Docker Compose / Single K8s cluster | Multi-region K8s, service mesh (Istio) |
| **Consensus** | IBFT 2.0, 4 validators | QBFT, 7+ validators, multi-region |
| **Privacy** | Public transactions within permissioned network | Tessera private transaction groups |
| **Smart Contracts** | 5 core contracts | 10+ contracts, oracle integration |
| **Upgradeability** | UUPS proxy, manual upgrade | Timelock + multi-sig governed upgrades |
| **API** | REST (FastAPI) | REST + GraphQL Federation |
| **Auth** | JWT + RBAC | JWT + RBAC + OAuth2 + mTLS |
| **Key Management** | HashiCorp Vault (dev mode) | Vault Enterprise + HSM |
| **Data Storage** | PostgreSQL + Redis | PostgreSQL (sharded) + MongoDB + Kafka + Data Warehouse |
| **Event Processing** | Direct DB writes from listener | Kafka event streaming + CQRS |
| **Monitoring** | Prometheus + Grafana | Full observability (metrics + traces + logs) |
| **Testing** | Foundry unit + integration | Foundry + chaos engineering + load testing |
| **Multi-tenancy** | Single bank | Multi-bank with tenant isolation |
| **External Integration** | None | KYC, AML, Payment Rails, Oracles |
| **Risk Scoring** | None | ML-based credit and fraud scoring |
| **Compliance Reporting** | Basic audit log | Automated regulatory reporting |
| **Disaster Recovery** | Manual backup/restore | Automated failover, multi-region replication |
| **Team Size** | 3-5 engineers | 15-25 engineers |
| **Timeline** | 3-4 months | 12-18 months post-MVP |

---

# 13. Mermaid Diagrams

## 13.1 MVP System Architecture Diagram

```mermaid
graph TB
    subgraph CLIENT["Client Layer"]
        WEB[Web Application]
        MOB[Mobile App]
        ADMIN[Admin Portal]
    end

    subgraph GATEWAY["API Gateway Layer"]
        KONG[Kong API Gateway<br/>Auth · Rate Limit · Routing]
    end

    subgraph BACKEND["Backend Services Layer"]
        CBS[Core Banking Service<br/>FastAPI/Python]
        LS[Loan Service<br/>FastAPI/Python]
        CLS[Credit Line Service<br/>FastAPI/Python]
        AUTH[Auth Service<br/>FastAPI + JWT]
        TXS[Transaction Service<br/>FastAPI + Celery]
        BLS[Blockchain Listener<br/>Node.js/NestJS]
    end

    subgraph QUEUE["Async Layer"]
        REDIS_Q[Redis<br/>Task Queue]
        CELERY[Celery Workers]
    end

    subgraph DATA["Data Layer"]
        PG[(PostgreSQL<br/>Accounts · Loans<br/>PII · Audit Logs)]
        REDIS_C[(Redis Cache<br/>Sessions · Balances)]
    end

    subgraph VAULT_LAYER["Security Layer"]
        VAULT[HashiCorp Vault<br/>Keys · Secrets]
    end

    subgraph BLOCKCHAIN["Hyperledger Besu Network"]
        direction TB
        subgraph CONTRACTS["Smart Contracts"]
            BR[BankRegistry.sol]
            AM[AccountManager.sol]
            LM[LoanManager.sol]
            CLM[CreditLineManager.sol]
            AC[AccessControl.sol]
        end
        NODE1[Besu Validator 1]
        NODE2[Besu Validator 2]
        NODE3[Besu Validator 3]
        NODE4[Besu Validator 4]
    end

    subgraph MONITOR["Monitoring"]
        PROM[Prometheus]
        GRAF[Grafana]
    end

    WEB --> KONG
    MOB --> KONG
    ADMIN --> KONG
    KONG --> AUTH
    KONG --> CBS
    KONG --> LS
    KONG --> CLS
    CBS --> TXS
    LS --> TXS
    CLS --> TXS
    TXS --> REDIS_Q
    REDIS_Q --> CELERY
    CELERY --> VAULT
    VAULT -->|signed tx| NODE1
    NODE1 <--> NODE2
    NODE2 <--> NODE3
    NODE3 <--> NODE4
    NODE4 <--> NODE1
    CONTRACTS --> NODE1
    BLS -->|WebSocket RPC| NODE1
    BLS --> PG
    CBS --> PG
    LS --> PG
    CLS --> PG
    CBS --> REDIS_C
    AUTH --> REDIS_C
    PROM --> CBS
    PROM --> LS
    PROM --> BLS
    PROM --> GRAF

    style BLOCKCHAIN fill:#1a1a2e,color:#fff
    style CONTRACTS fill:#16213e,color:#fff
    style BACKEND fill:#0f3460,color:#fff
    style GATEWAY fill:#533483,color:#fff
    style DATA fill:#2d6a4f,color:#fff
    style VAULT_LAYER fill:#b5451b,color:#fff
```

## 13.2 Future-State System Architecture Diagram

```mermaid
graph TB
    subgraph EXTERNAL["External Systems"]
        KYC[KYC/AML Provider<br/>Jumio · Onfido]
        PAYMENT[Payment Rails<br/>SWIFT · ACH · SEPA]
        ORACLE[Chainlink Oracle<br/>Rate Feeds]
        REGULATOR[Regulatory Reporting<br/>Portal]
    end

    subgraph CLIENT["Client Layer"]
        WEB[Web App]
        MOB[Mobile App]
        ADMIN[Admin Portal]
        PARTNER[Partner API]
    end

    subgraph GATEWAY["API Gateway + GraphQL"]
        KONG[Kong API Gateway]
        GQL[GraphQL Federation<br/>Gateway]
    end

    subgraph SERVICES["Microservices - Kubernetes"]
        CBS[Core Banking<br/>Service]
        LS[Loan Origination<br/>Service]
        CLS[Credit Line<br/>Service]
        RS[Risk Scoring<br/>Service ML]
        SS[Settlement<br/>Service]
        KYC_SVC[KYC Integration<br/>Service]
        PAY_SVC[Payment Rail<br/>Service]
        RPT[Reporting<br/>Service]
        NOTIF[Notification<br/>Service]
        BLS[Blockchain Listener<br/>Scaled]
        TXS[Transaction<br/>Service]
    end

    subgraph KAFKA["Event Streaming - Apache Kafka"]
        K1[accounts.events]
        K2[loans.events]
        K3[credit.events]
        K4[settlement.events]
        K5[compliance.events]
    end

    subgraph DATA["Data Layer"]
        PG[(PostgreSQL<br/>Sharded + Replicas)]
        MONGO[(MongoDB<br/>Analytics)]
        REDIS_C[(Redis Cluster)]
        DW[(Data Warehouse<br/>Snowflake)]
    end

    subgraph ML["AI/ML Layer"]
        MLFLOW[MLflow Registry]
        RISK_MODEL[Credit Risk Model]
        FRAUD_MODEL[Fraud Detection]
    end

    subgraph VAULT_LAYER["Security"]
        VAULT[Vault Enterprise + HSM]
        ISTIO[Istio Service Mesh<br/>mTLS]
    end

    subgraph BLOCKCHAIN["Hyperledger Besu - Multi-Region"]
        subgraph CONTRACTS["Extended Smart Contracts"]
            BR[BankRegistry]
            AM[AccountManager]
            LM[LoanManager]
            CLM[CreditLineManager]
            SE[SettlementEngine]
            RSO[RiskScoreOracle]
            MTR[MultiTenantRegistry]
            CR[ComplianceRegistry]
        end
        TESSERA[Tessera<br/>Private Tx Manager]
        NODE_R1[Region 1 Validators]
        NODE_R2[Region 2 Validators]
        NODE_R3[Region 3 Validators]
    end

    subgraph OBS["Observability"]
        PROM[Prometheus]
        GRAF[Grafana]
        JAEGER[Jaeger Tracing]
        ELK[ELK Stack]
    end

    CLIENT --> KONG
    PARTNER --> KONG
    KONG --> GQL
    GQL --> SERVICES
    SERVICES <--> KAFKA
    KAFKA --> BLS
    SERVICES --> DATA
    SERVICES <--> VAULT_LAYER
    RS --> ML
    BLS --> NODE_R1
    TXS --> VAULT
    VAULT -->|signed tx| NODE_R1
    NODE_R1 <--> NODE_R2
    NODE_R2 <--> NODE_R3
    TESSERA --> NODE_R1
    CONTRACTS --> NODE_R1
    ORACLE --> RSO
    KYC_SVC --> KYC
    PAY_SVC --> PAYMENT
    RPT --> REGULATOR
    DW --> RPT
    MONGO --> DW
    PG --> DW
    SERVICES --> OBS

    style BLOCKCHAIN fill:#1a1a2e,color:#fff
    style SERVICES fill:#0f3460,color:#fff
    style KAFKA fill:#6b2d8b,color:#fff
    style ML fill:#1b4332,color:#fff
    style EXTERNAL fill:#7f4f24,color:#fff
```

## 13.3 Smart Contract Interaction Flow

```mermaid
sequenceDiagram
    actor BankAdmin as Bank Admin
    actor LoanOfficer as Loan Officer
    actor Borrower as Borrower
    participant API as Backend API
    participant TXS as Transaction Service
    participant VAULT as HashiCorp Vault
    participant BESU as Hyperledger Besu
    participant BR as BankRegistry.sol
    participant AM as AccountManager.sol
    participant LM as LoanManager.sol
    participant CLM as CreditLineManager.sol
    participant AC as AccessControl.sol
    participant BLS as Blockchain Listener
    participant PG as PostgreSQL

    Note over BankAdmin,PG: Phase 1 - Bank & Account Setup

    BankAdmin->>API: POST /banks {bankId, metadata}
    API->>TXS: buildTx(BR.registerBank)
    TXS->>VAULT: signTransaction(tx)
    VAULT-->>TXS: signedTx
    TXS->>BESU: eth_sendRawTransaction
    BESU->>BR: registerBank(bankId, metadataHash)
    BR->>AC: checkRole(BANK_ADMIN_ROLE)
    AC-->>BR: authorized
    BR-->>BESU: emit BankRegistered
    BESU-->>BLS: event BankRegistered
    BLS->>PG: INSERT banks record
    BLS-->>API: webhook notification
    API-->>BankAdmin: 201 Bank Registered

    BankAdmin->>API: POST /accounts {accountId, bankId, customerHash}
    API->>TXS: buildTx(AM.createAccount)
    TXS->>VAULT: signTransaction(tx)
    VAULT-->>TXS: signedTx
    TXS->>BESU: eth_sendRawTransaction
    BESU->>AM: createAccount(accountId, bankId, customerHash)
    AM->>AC: checkRole(ACCOUNT_MANAGER_ROLE)
    AC-->>AM: authorized
    AM-->>BESU: emit AccountCreated
    BESU-->>BLS: event AccountCreated
    BLS->>PG: INSERT accounts record
    API-->>BankAdmin: 201 Account Created

    Note over LoanOfficer,PG: Phase 2 - Loan Origination

    LoanOfficer->>API: POST /loans {loanId, accountId, principal, rate, term}
    API->>TXS: buildTx(LM.originateLoan)
    TXS->>VAULT: signTransaction(tx)
    VAULT-->>TXS: signedTx
    TXS->>BESU: eth_sendRawTransaction
    BESU->>LM: originateLoan(loanId, accountId, principal, rate, term)
    LM->>AC: checkRole(LOAN_OFFICER_ROLE)
    AC-->>LM: authorized
    LM->>AM: verifyAccountExists(accountId)
    AM-->>LM: account valid
    LM-->>BESU: emit LoanOriginated (state: PENDING)
    BESU-->>BLS: event LoanOriginated
    BLS->>PG: INSERT loans record (PENDING)

    LoanOfficer->>API: PUT /loans/{loanId}/approve
    API->>TXS: buildTx(LM.approveLoan)
    TXS->>BESU: eth_sendRawTransaction
    BESU->>LM: approveLoan(loanId)
    LM->>AC: checkRole(LOAN_OFFICER_ROLE)
    LM-->>BESU: emit LoanApproved (state: APPROVED)
    BESU-->>BLS: event LoanApproved
    BLS->>PG: UPDATE loans (APPROVED)

    Note over LoanOfficer,PG: Phase 3 - Disbursement

    LoanOfficer->>API: PUT /loans/{loanId}/disburse
    API->>TXS: buildTx(LM.disburseLoan)
    TXS->>BESU: eth_sendRawTransaction
    BESU->>LM: disburseLoan(loanId)
    LM->>AM: deposit(accountId, principal)
    AM-->>LM: balance updated
    LM-->>BESU: emit LoanDisbursed (state: ACTIVE)
    BESU-->>BLS: event LoanDisbursed
    BLS->>PG: UPDATE loans (ACTIVE), INSERT transaction

    Note over Borrower,PG: Phase 4 - Credit Line Assignment

    LoanOfficer->>API: POST /credit-lines {creditLineId, accountId, limit, rate}
    API->>TXS: buildTx(CLM.assignCreditLine)
    TXS->>BESU: eth_sendRawTransaction
    BESU->>CLM: assignCreditLine(creditLineId, accountId, limit, rate)
    CLM->>AC: checkRole(CREDIT_OFFICER_ROLE)
    CLM-->>BESU: emit CreditLineAssigned
    BESU-->>BLS: event CreditLineAssigned
    BLS->>PG: INSERT credit_lines record

    Borrower->>API: POST /credit-lines/{id}/drawdown {amount}
    API->>TXS: buildTx(CLM.drawdown)
    TXS->>BESU: eth_sendRawTransaction
    BESU->>CLM: drawdown(creditLineId, amount)
    CLM->>CLM: checkAvailableCredit(amount)
    CLM->>AM: deposit(accountId, amount)
    CLM-->>BESU: emit Drawdown
    BESU-->>BLS: event Drawdown
    BLS->>PG: UPDATE credit_lines, INSERT transaction
```

## 13.4 On-Chain vs Off-Chain Data Separation

```mermaid
graph TB
    subgraph ONCHAIN["🔗 ON-CHAIN — Hyperledger Besu"]
        direction TB
        subgraph AM_DATA["AccountManager.sol State"]
            AB[Account Balances<br/>mapping accountId → uint256]
            AS[Account Status<br/>ACTIVE · FROZEN · CLOSED]
            CH[Customer Hash<br/>keccak256 of PII]
        end
        subgraph LM_DATA["LoanManager.sol State"]
            LP[Loan Principal<br/>uint256]
            LR[Interest Rate<br/>uint256 basis points]
            LT[Loan Term<br/>uint256 months]
            LST[Loan State Machine<br/>PENDING→APPROVED→ACTIVE→CLOSED]
            LO[Outstanding Balance<br/>uint256]
            RPH[Repayment Hashes<br/>bytes32 array]
        end
        subgraph CLM_DATA["CreditLineManager.sol State"]
            CLL[Credit Limit<br/>uint256]
            CLU[Utilized Amount<br/>uint256]
            CLST[Credit Line Status<br/>ACTIVE · SUSPENDED]
        end
        subgraph AC_DATA["AccessControl.sol State"]
            ROLES[Role Assignments<br/>address → bytes32 role]
        end
        subgraph EVENTS["Emitted Events - Indexed"]
            EV1[AccountCreated]
            EV2[Deposit · Withdrawal · Transfer]
            EV3[LoanOriginated · Approved · Disbursed]
            EV4[RepaymentMade · LoanClosed]
            EV5[CreditLineAssigned · Drawdown]
        end
    end

    subgraph OFFCHAIN["🗄️ OFF-CHAIN — PostgreSQL + Object Storage"]
        direction TB
        subgraph PII_DATA["PII Store - Encrypted"]
            CUST[customers table<br/>name · SSN · DOB · address<br/>AES-256-GCM encrypted]
            KYC_DOC[KYC Documents<br/>S3 Encrypted Storage]
            CONTACT[Contact Info<br/>email · phone]
        end
        subgraph OPS_DATA["Operational Data"]
            ACC_META[accounts table<br/>account_id · bank_id<br/>on_chain_tx_hash · created_at]
            LOAN_META[loans table<br/>loan_id · application_data<br/>underwriting_notes · officer_id]
            TX_HIST[transactions table<br/>full transaction history<br/>indexed for queries]
            AUDIT[audit_logs table<br/>append-only · SHA-256 chained]
        end
        subgraph ANALYTICS["Analytics - MongoDB"]
            TX_ANALYTICS[Transaction Analytics]
            PORTFOLIO[Portfolio Metrics]
            RISK_DATA[Risk Indicators]
        end
        subgraph CACHE["Cache - Redis"]
            BAL_CACHE[Balance Cache<br/>TTL: 30s]
            SESSION[User Sessions<br/>TTL: 15min]
            NONCE[TX Nonce Cache]
        end
    end

    subgraph LINK["🔗 Data Linkage"]
        HASH_LINK[customerHash on-chain<br/>= keccak256 PII off-chain<br/>Verifiable · Privacy-preserving]
        ID_LINK[accountId · loanId<br/>bytes32 keys shared<br/>across on-chain and off-chain]
        TX_LINK[tx_hash stored off-chain<br/>links to on-chain event<br/>for audit verification]
    end

    AM_DATA -.->|accountId reference| ACC_META
    LM_DATA -.->|loanId reference| LOAN_META
    CH -.->|hash verification| CUST
    EVENTS -.->|indexed by listener| TX_HIST
    EVENTS -.->|indexed by listener| AUDIT
    BAL_CACHE -.->|cache of| AB
    LINK -.->|bridges| ONCHAIN
    LINK -.->|bridges| OFFCHAIN

    style ONCHAIN fill:#1a1a2e,color:#e0e0e0
    style OFFCHAIN fill:#1b4332,color:#e0e0e0
    style LINK fill:#4a1942,color:#e0e0e0
    style AM_DATA fill:#16213e,color:#fff
    style LM_DATA fill:#16213e,color:#fff
    style CLM_DATA fill:#16213e,color:#fff
    style AC_DATA fill:#16213e,color:#fff
    style EVENTS fill:#0d3b2e,color:#fff
    style PII_DATA fill:#3d0c02,color:#fff
    style OPS_DATA fill:#1b3a2d,color:#fff
    style ANALYTICS fill:#2d4a1e,color:#fff
    style CACHE fill:#4a3728,color:#fff
```

## 13.5 Transaction Lifecycle — Loan Issuance → Repayment → Settlement

```mermaid
stateDiagram-v2
    [*] --> LoanApplication : Borrower Applies

    state LoanApplication {
        [*] --> OffChainCapture : Capture PII + Application Data
        OffChainCapture --> KYCCheck : Submit to KYC Provider
        KYCCheck --> CreditAssessment : KYC Passed
        KYCCheck --> Rejected : KYC Failed
        CreditAssessment --> UnderwritingDecision : Risk Score Calculated
    }

    LoanApplication --> LoanOrigination : Application Approved

    state LoanOrigination {
        [*] --> SmartContractCreate : LM.originateLoan()
        SmartContractCreate --> PENDING : State = PENDING
        PENDING --> OfficerReview : Loan Officer Reviews
        OfficerReview --> APPROVED : LM.approveLoan()
        OfficerReview --> DECLINED : Declined
    }

    LoanOrigination --> LoanDisbursement : Approved

    state LoanDisbursement {
        [*] --> FundsCheck : Verify Bank Liquidity
        FundsCheck --> AccountCredit : LM.disburseLoan()
        AccountCredit --> BalanceUpdate : AM.deposit() called
        BalanceUpdate --> ACTIVE : State = ACTIVE
        ACTIVE --> EventEmitted : LoanDisbursed event
        EventEmitted --> OffChainIndexed : Listener indexes event
    }

    LoanDisbursement --> RepaymentPhase : Loan Active

    state RepaymentPhase {
        [*] --> ScheduleGenerated : Amortization schedule off-chain
        ScheduleGenerated --> PaymentDue : Payment Due Date
        PaymentDue --> PaymentReceived : Borrower Makes Payment
        PaymentReceived --> RepaymentTx : LM.makeRepayment()
        RepaymentTx --> BalanceReduced : Outstanding balance updated
        BalanceReduced --> PartiallyRepaid : Outstanding > 0
        BalanceReduced --> FullyRepaid : Outstanding = 0
        PartiallyRepaid --> PaymentDue : Next payment cycle
        PaymentDue --> MissedPayment : Payment Not Received
        MissedPayment --> GracePeriod : Within grace period
        GracePeriod --> PaymentDue : Payment received
        GracePeriod --> DEFAULT : Grace period expired
    }

    RepaymentPhase --> LoanClosure : Fully Repaid
    RepaymentPhase --> DefaultHandling : Defaulted

    state LoanClosure {
        [*] --> CloseLoanTx : LM.closeLoan()
        CloseLoanTx --> CLOSED : State = CLOSED
        CLOSED --> SettlementTrigger : Settlement Engine triggered
        SettlementTrigger --> FinalReconciliation : Off-chain reconciliation
        FinalReconciliation --> AuditRecord : Immutable audit entry
        AuditRecord --> [*] : Loan lifecycle complete
    }

    state DefaultHandling {
        [*] --> DefaultTx : LM.defaultLoan()
        DefaultTx --> DEFAULTED : State = DEFAULTED
        DEFAULTED --> CollectionProcess : Off-chain collections
        CollectionProcess --> RecoveryAttempt : Recovery workflow
        RecoveryAttempt --> PartialRecovery : Partial recovery
        RecoveryAttempt --> WriteOff : Write-off decision
        PartialRecovery --> AuditRecord2 : Record recovery
        WriteOff --> AuditRecord2 : Record write-off
    }

    LoanClosure --> [*]
    DefaultHandling --> [*]
    Rejected --> [*]
```

## 13.6 Full Transaction Lifecycle Flow (Sequence)

```mermaid
sequenceDiagram
    participant B as Borrower
    participant API as API Gateway
    participant LS as Loan Service
    participant RS as Risk Service
    participant TXS as Transaction Service
    participant VAULT as Vault/HSM
    participant BESU as Besu Network
    participant LM as LoanManager.sol
    participant AM as AccountManager.sol
    participant BLS as Blockchain Listener
    participant KAFKA as Kafka
    participant PG as PostgreSQL
    participant NOTIF as Notification Service

    rect rgb(20, 40, 80)
        Note over B,NOTIF: PHASE 1 — LOAN ORIGINATION
        B->>API: POST /loans (application data)
        API->>LS: createLoan(application)
        LS->>RS: assessRisk(accountId, amount)
        RS-->>LS: riskScore, recommendation
        LS->>PG: INSERT loan_application (PENDING)
        LS->>TXS: submitTx(LM.originateLoan)
        TXS->>VAULT: sign(tx)
        VAULT-->>TXS: signedTx
        TXS->>BESU: eth_sendRawTransaction
        BESU->>LM: originateLoan(loanId, accountId, principal, rate, term)
        LM-->>BESU: emit LoanOriginated
        BESU-->>BLS: LoanOriginated event
        BLS->>KAFKA: publish loans.originated
        KAFKA-->>PG: consumer updates loan state
        KAFKA-->>NOTIF: consumer sends notification
        NOTIF-->>B: "Loan application received"
        LS-->>API: 201 {loanId, status: PENDING}
        API-->>B: Loan created
    end

    rect rgb(20, 60, 40)
        Note over B,NOTIF: PHASE 2 — APPROVAL & DISBURSEMENT
        Note over LS: Loan Officer approves via Admin Portal
        LS->>TXS: submitTx(LM.approveLoan)
        TXS->>VAULT: sign(tx)
        VAULT-->>TXS: signedTx
        TXS->>BESU: eth_sendRawTransaction
        BESU->>LM: approveLoan(loanId)
        LM-->>BESU: emit LoanApproved
        BESU-->>BLS: LoanApproved event
        BLS->>KAFKA: publish loans.approved
        KAFKA-->>PG: update loan state APPROVED
        KAFKA-->>NOTIF: notify borrower
        NOTIF-->>B: "Loan approved!"

        Note over LS: Disbursement triggered
        LS->>TXS: submitTx(LM.disburseLoan)
        TXS->>VAULT: sign(tx)
        VAULT-->>TXS: signedTx
        TXS->>BESU: eth_sendRawTransaction
        BESU->>LM: disburseLoan(loanId)
        LM->>AM: deposit(accountId, principal)
        AM-->>LM: balance updated on-chain
        LM-->>BESU: emit LoanDisbursed
        BESU-->>BLS: LoanDisbursed event
        BLS->>KAFKA: publish loans.disbursed
        KAFKA-->>PG: update loan ACTIVE, insert transaction
        NOTIF-->>B: "Funds disbursed to account"
    end

    rect rgb(60, 20, 60)
        Note over B,NOTIF: PHASE 3 — REPAYMENT
        B->>API: POST /loans/{id}/repayment {amount}
        API->>LS: processRepayment(loanId, amount)
        LS->>PG: validate repayment amount
        LS->>TXS: submitTx(LM.makeRepayment)
        TXS->>VAULT: sign(tx)
        VAULT-->>TXS: signedTx
        TXS->>BESU: eth_sendRawTransaction
        BESU->>LM: makeRepayment(loanId, amount)
        LM->>LM: calculatePrincipalInterest(amount)
        LM->>AM: withdraw(accountId, amount)
        AM-->>LM: balance reduced
        LM-->>BESU: emit RepaymentMade(outstanding)
        BESU-->>BLS: RepaymentMade event
        BLS->>KAFKA: publish loans.repayment
        KAFKA-->>PG: update outstanding balance
        KAFKA-->>NOTIF: payment confirmation
        NOTIF-->>B: "Payment of $X received. Outstanding: $Y"
    end

    rect rgb(60, 40, 20)
        Note over B,NOTIF: PHASE 4 — SETTLEMENT & CLOSURE
        Note over LM: Outstanding balance reaches 0
        LS->>TXS: submitTx(LM.closeLoan)
        TXS->>BESU: eth_sendRawTransaction
        BESU->>LM: closeLoan(loanId)
        LM-->>BESU: emit LoanClosed
        BESU-->>BLS: LoanClosed event
        BLS->>KAFKA: publish loans.closed
        KAFKA-->>PG: update loan state CLOSED
        KAFKA-->>PG: insert final audit record
        KAFKA-->>NOTIF: closure notification
        NOTIF-->>B: "Loan fully repaid and closed. Congratulations!"
        Note over PG: Immutable audit trail complete<br/>On-chain state: CLOSED<br/>Off-chain: Full history preserved
    end
```

---

# 14. Deployment Strategy

## 14.1 MVP Deployment

```yaml
# docker-compose.yml structure (MVP)
services:
  besu-node-1:        # Validator 1 (bootnode)
  besu-node-2:        # Validator 2
  besu-node-3:        # Validator 3
  besu-node-4:        # Validator 4
  core-banking-api:   # FastAPI service
  loan-service:       # FastAPI service
  credit-line-service: # FastAPI service
  auth-service:       # FastAPI service
  transaction-service: # FastAPI + Celery
  blockchain-listener: # Node.js service
  celery-worker:      # Celery workers
  postgres:           # PostgreSQL
  redis:              # Redis
  vault:              # HashiCorp Vault (dev mode)
  kong:               # API Gateway
  prometheus:         # Metrics
  grafana:            # Dashboards
```

## 14.2 Hardhat Deployment Scripts

```javascript
// deploy/01_deploy_access_control.js
// deploy/02_deploy_bank_registry.js
// deploy/03_deploy_account_manager.js
// deploy/04_deploy_loan_manager.js
// deploy/05_deploy_credit_line_manager.js
// deploy/06_configure_roles.js
// deploy/07_verify_deployment.js

// Deployment order respects contract dependencies
// All contracts deployed as UUPS proxies
// Role configuration post-deployment
// Deployment artifacts saved for frontend/backend integration
```

## 14.3 Foundry Configuration

```toml
# foundry.toml
[profile.default]
src = "src"
out = "out"
libs = ["lib"]
solc = "0.8.24"
optimizer = true
optimizer_runs = 200
via_ir = false

[profile.default.fuzz]
runs = 10000
max_test_rejects = 65536

[profile.default.invariant]
runs = 256
depth = 15
call_override = false

[rpc_endpoints]
besu_local = "http://localhost:8545"
besu_testnet = "${BESU_TESTNET_RPC}"
besu_mainnet = "${BESU_MAINNET_RPC}"

[etherscan]
besu_local = { key = "PLACEHOLDER", url = "http://localhost:4000/api" }
```

---

# 15. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Smart contract vulnerability | Medium | Critical | Foundry fuzz/invariant tests, third-party audit, Slither/MythX |
| Private key compromise | Low | Critical | HSM, Vault, multi-sig, key rotation |
| Besu node failure | Medium | High | 4+ validators, IBFT 2.0 fault tolerance (f = (n-1)/3) |
| Database corruption | Low | High | ACID transactions, point-in-time recovery, replicas |
| PII data breach | Low | Critical | Encryption at rest/transit, access controls, audit logs |
| Regulatory non-compliance | Low | Critical | Compliance-first design, legal review, automated reporting |
| Blockchain reorganization | Very Low | Medium | Sufficient confirmation blocks (12+) before finality |
| Service dependency failure | Medium | Medium | Circuit breakers, retry logic, graceful degradation |
| Scalability bottleneck | Medium | Medium | Load testing, HPA, caching strategy |
| Upgrade proxy storage collision | Low | Critical | OZ Upgrades plugin validation, storage layout tests |

---

# Appendix A: Directory Structure

```
banking-platform/
├── contracts/                    # Foundry project
│   ├── src/
│   │   ├── core/
│   │   │   ├── BankRegistry.sol
│   │   │   ├── AccountManager.sol
│   │   │   ├── LoanManager.sol
│   │   │   └── CreditLineManager.sol
│   │   ├── access/
│   │   │   └── BankingAccessControl.sol
│   │   ├── proxy/
│   │   │   └── ProxyAdmin.sol
│   │   └── interfaces/
│   │       ├── IBankRegistry.sol
│   │       ├── IAccountManager.sol
│   │       ├── ILoanManager.sol
│   │       └── ICreditLineManager.sol
│   ├── test/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── fuzz/
│   │   ├── invariant/
│   │   └── simulation/
│   ├── script/                   # Foundry scripts
│   └── foundry.toml
│
├── deploy/                       # Hardhat deployment
│   ├── hardhat.config.ts
│   ├── deploy/
│   │   ├── 01_access_control.ts
│   │   ├── 02_bank_registry.ts
│   │   ├── 03_account_manager.ts
│   │   ├── 04_loan_manager.ts
│   │   ├── 05_credit_line_manager.ts
│   │   └── 06_configure_roles.ts
│   └── tasks/
│
├── backend/
│   ├── core-banking-service/     # FastAPI
│   ├── loan-service/             # FastAPI
│   ├── credit-line-service/      # FastAPI
│   ├── auth-service/             # FastAPI
│   ├── transaction-service/      # FastAPI + Celery
│   └── blockchain-listener/      # Node.js/NestJS
│
├── infrastructure/
│   ├── docker/
│   │   └── docker-compose.yml
│   ├── kubernetes/
│   │   ├── namespaces/
│   │   ├── deployments/
│   │   ├── services/
│   │   └── hpa/
│   ├── terraform/
│   │   ├── modules/
│   │   └── environments/
│   └── vault/
│       └── policies/
│
├── besu/
│   ├── genesis.json
│   ├── config.toml
│   └── node-configs/
│
└── docs/
    ├── architecture/
    ├── api/
    ├── runbooks/
    └── compliance/
```

---

*Document prepared by: Director of Engineering / Enterprise Architect*
*Review cycle: Quarterly or upon major architectural change*
*Next review date: July 3, 2026*