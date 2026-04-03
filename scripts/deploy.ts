import { ethers } from "hardhat";
import * as fs from "fs";
import * as path from "path";

interface DeploymentInfo {
  network: string;
  contractAddress: string;
  deployerAddress: string;
  deploymentTime: string;
  blockNumber: number;
}

async function main(): Promise<string> {
  console.log("Deploying LoanManager contract...");

  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);

  const LoanManager = await ethers.getContractFactory("LoanManager");
  const loanManager = await LoanManager.deploy();

  await loanManager.waitForDeployment();

  console.log("LoanManager deployed to:", await loanManager.getAddress());

  // Save deployment info
  const deploymentInfo: DeploymentInfo = {
    network: (await ethers.provider.getNetwork()).name,
    contractAddress: await loanManager.getAddress(),
    deployerAddress: deployer.address,
    deploymentTime: new Date().toISOString(),
    blockNumber: await ethers.provider.getBlockNumber(),
  };

  const deploymentDir = path.join(__dirname, "../deployments");
  if (!fs.existsSync(deploymentDir)) {
    fs.mkdirSync(deploymentDir, { recursive: true });
  }

  const networkName = (await ethers.provider.getNetwork()).name;
  fs.writeFileSync(
    path.join(deploymentDir, `${networkName}-deployment.json`),
    JSON.stringify(deploymentInfo, null, 2)
  );

  console.log(
    "Deployment info saved to:",
    path.join(deploymentDir, `${networkName}-deployment.json`)
  );

  return await loanManager.getAddress();
}

main()
  .then(() => process.exit(0))
  .catch((error: Error) => {
    console.error(error);
    process.exit(1);
  });
