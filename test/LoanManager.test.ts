import { expect } from "chai";
import { ethers } from "hardhat";
import { SignerWithAddress } from "@nomiclabs/hardhat-ethers/signers";
import { LoanManager } from "../typechain-types";

describe("LoanManager", function () {
  let loanManager: LoanManager;
  let owner: SignerWithAddress;
  let addr1: SignerWithAddress;
  let addr2: SignerWithAddress;

  beforeEach(async function () {
    [owner, addr1, addr2] = await ethers.getSigners();

    const LoanManager = await ethers.getContractFactory("LoanManager");
    loanManager = (await LoanManager.deploy()) as LoanManager;
    await loanManager.deployed();
  });

  describe("Entity Management", function () {
    it("Should create an entity", async function () {
      const tx = await loanManager.createEntity("EntityA_Region1", "Region1", 100);
      await tx.wait();

      const entity = await loanManager.getEntity("EntityA_Region1");
      expect(entity.entityId).to.equal("EntityA_Region1");
      expect(entity.region).to.equal("Region1");
      expect(entity.totalFunds).to.equal(ethers.utils.parseEther("100"));
      expect(entity.active).to.be.true;
    });

    it("Should not create duplicate entity", async function () {
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);

      await expect(
        loanManager.createEntity("EntityA_Region1", "Region2", 200)
      ).to.be.revertedWith("Entity already exists");
    });

    it("Should return list of all entities", async function () {
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);
      await loanManager.createEntity("EntityA_Region2", "Region2", 200);

      const entities = await loanManager.getAllEntities();
      expect(entities.length).to.equal(2);
      expect(entities[0]).to.equal("EntityA_Region1");
      expect(entities[1]).to.equal("EntityA_Region2");
    });

    it("Should get entity balance", async function () {
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);

      const [available, total] = await loanManager.getEntityBalance("EntityA_Region1");
      expect(available).to.equal(ethers.utils.parseEther("100"));
      expect(total).to.equal(ethers.utils.parseEther("100"));
    });
  });

  describe("Account Management", function () {
    beforeEach(async function () {
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);
    });

    it("Should create an account", async function () {
      const tx = await loanManager.createAccount("A_R1_1", "EntityA_Region1", 10);
      await tx.wait();

      const account = await loanManager.getAccount("A_R1_1");
      expect(account.accountId).to.equal("A_R1_1");
      expect(account.lineOfCredit).to.equal(ethers.utils.parseEther("10"));
      expect(account.balance).to.equal(0);
      expect(account.active).to.be.true;
    });

    it("Should not create account for non-existent entity", async function () {
      await expect(
        loanManager.createAccount("A_R1_1", "NonExistent", 10)
      ).to.be.revertedWith("Entity does not exist");
    });

    it("Should return list of all accounts", async function () {
      await loanManager.createAccount("A_R1_1", "EntityA_Region1", 10);
      await loanManager.createAccount("A_R1_2", "EntityA_Region1", 10);

      const accounts = await loanManager.getAllAccounts();
      expect(accounts.length).to.equal(2);
    });
  });

  describe("Loan Operations", function () {
    beforeEach(async function () {
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);
      await loanManager.createAccount("A_R1_1", "EntityA_Region1", 10);
    });

    it("Should issue a loan", async function () {
      const tx = await loanManager.giveLoan("A_R1_1", 5, "EntityA_Region1");
      const receipt = await tx.wait();

      const account = await loanManager.getAccount("A_R1_1");
      expect(account.balance).to.equal(ethers.utils.parseEther("5"));
      expect(account.outstandingLoan).to.equal(ethers.utils.parseEther("5"));
    });

    it("Should not issue loan exceeding line of credit", async function () {
      await expect(
        loanManager.giveLoan("A_R1_1", 15, "EntityA_Region1")
      ).to.be.revertedWith("Loan exceeds line of credit");
    });

    it("Should not issue loan when entity has insufficient funds", async function () {
      // Create second account
      await loanManager.createAccount("A_R1_2", "EntityA_Region1", 100);

      // Issue loan to first account
      await loanManager.giveLoan("A_R1_1", 10, "EntityA_Region1");

      // Try to issue another 95K loan (only 90 available)
      await expect(
        loanManager.giveLoan("A_R1_2", 95, "EntityA_Region1")
      ).to.be.revertedWith("Entity has insufficient funds");
    });

    it("Should update entity balance after loan", async function () {
      await loanManager.giveLoan("A_R1_1", 7, "EntityA_Region1");

      const [available, total] = await loanManager.getEntityBalance("EntityA_Region1");
      expect(available).to.equal(ethers.utils.parseEther("93"));
      expect(total).to.equal(ethers.utils.parseEther("100"));
    });

    it("Should repay loan", async function () {
      await loanManager.giveLoan("A_R1_1", 5, "EntityA_Region1");

      const tx = await loanManager.repayLoan("A_R1_1", 3, "EntityA_Region1");
      await tx.wait();

      const account = await loanManager.getAccount("A_R1_1");
      expect(account.balance).to.equal(ethers.utils.parseEther("2"));
      expect(account.outstandingLoan).to.equal(ethers.utils.parseEther("2"));
    });

    it("Should not repay loan exceeding balance", async function () {
      await loanManager.giveLoan("A_R1_1", 5, "EntityA_Region1");

      await expect(
        loanManager.repayLoan("A_R1_1", 10, "EntityA_Region1")
      ).to.be.revertedWith("Insufficient balance for repayment");
    });

    it("Should restore entity balance after repayment", async function () {
      await loanManager.giveLoan("A_R1_1", 7, "EntityA_Region1");
      await loanManager.repayLoan("A_R1_1", 7, "EntityA_Region1");

      const [available, total] = await loanManager.getEntityBalance("EntityA_Region1");
      expect(available).to.equal(ethers.utils.parseEther("100"));
    });
  });

  describe("Complete Scenario", function () {
    it("Should execute the complete demo scenario", async function () {
      // Step 1: Create entities
      await loanManager.createEntity("EntityA_Region1", "Region1", 100);
      await loanManager.createEntity("EntityA_Region2", "Region2", 200);

      // Step 2: Create accounts
      await loanManager.createAccount("A_R1_1", "EntityA_Region1", 10);
      await loanManager.createAccount("A_R1_2", "EntityA_Region1", 10);
      await loanManager.createAccount("A_R2_1", "EntityA_Region2", 5);
      await loanManager.createAccount("A_R2_2", "EntityA_Region2", 5);

      // Step 3: Issue loans
      await loanManager.giveLoan("A_R1_1", 7, "EntityA_Region1");
      await loanManager.giveLoan("A_R1_2", 2, "EntityA_Region1");
      await loanManager.giveLoan("A_R2_1", 1, "EntityA_Region2");

      // Step 4: Check balances after loans
      let entity1 = await loanManager.getEntity("EntityA_Region1");
      expect(entity1.totalLoaned).to.equal(ethers.utils.parseEther("9"));

      let entity2 = await loanManager.getEntity("EntityA_Region2");
      expect(entity2.totalLoaned).to.equal(ethers.utils.parseEther("1"));

      // Step 5: Repay loans
      await loanManager.repayLoan("A_R1_2", 2, "EntityA_Region1");
      await loanManager.repayLoan("A_R2_1", 1, "EntityA_Region2");

      // Step 6: Check final balances
      entity1 = await loanManager.getEntity("EntityA_Region1");
      expect(entity1.totalLoaned).to.equal(ethers.utils.parseEther("7"));

      entity2 = await loanManager.getEntity("EntityA_Region2");
      expect(entity2.totalLoaned).to.equal(0);

      // Verify transaction count
      const txCount = await loanManager.getTransactionCount();
      expect(txCount).to.equal(5);
    });
  });
});
