#!/usr/bin/env node
/**
 * Deploy AgentPay Contracts
 * @description Deploys PaymentStream and AgentRegistry to specified network
 */

const { ethers } = require("hardhat");

async function main() {
  console.log("🚀 Deploying AgentPay Contracts...\n");

  const [deployer] = await ethers.getSigners();
  console.log(`Deploying with account: ${deployer.address}`);
  console.log(`Balance: ${ethers.formatEther(await deployer.getBalance())} ETH\n`);

  // Deploy PaymentStream
  console.log("📜 Deploying PaymentStream...");
  const PaymentStream = await ethers.getContractFactory("PaymentStream");
  const paymentStream = await PaymentStream.deploy();
  await paymentStream.waitForDeployment();
  const paymentStreamAddress = await paymentStream.getAddress();
  console.log(`✅ PaymentStream deployed at: ${paymentStreamAddress}\n`);

  // Deploy AgentRegistry
  console.log("📋 Deploying AgentRegistry...");
  const AgentRegistry = await ethers.getContractFactory("AgentRegistry");
  const agentRegistry = await AgentRegistry.deploy();
  await agentRegistry.waitForDeployment();
  const agentRegistryAddress = await agentRegistry.getAddress();
  console.log(`✅ AgentRegistry deployed at: ${agentRegistryAddress}\n`);

  // Create interaction script
  const scripts = [
    `// Create streaming payment
    const streamTx = await paymentStream.createStream(
      recipientAddress,    // Agent address
      ethers.parseUnits("0.001", 18),  // 0.001 ETH per second
      ethers.parseUnits("1", 18)       // 1 ETH total
    );
    await streamTx.wait();`,

    `// Start streaming
    await paymentStream.startStream(streamId);`,

    `// Claim payments
    const claimable = await paymentStream.getClaimableAmount(streamId);
    await paymentStream.claim(streamId);`,

    `// Register agent
    const registerTx = await agentRegistry.registerAgent(
      "MyAI-Agent",
      "ipfs://QmYourMetadataURI"
    );
    await registerTx.wait();`,

    `// Set payment channel
    await agentRegistry.setPaymentChannel(
      agentId,
      paymentStreamAddress
    );`,

    `// Activate agent
    await agentRegistry.activateAgent(agentId);`
  ];

  console.log("📝 Interaction Examples:");
  scripts.forEach((script, i) => {
    console.log(`\n--- Example ${i + 1} ---`);
    console.log(script);
  });

  console.log("\n🎉 Deployment Complete!");
  console.log("=".repeat(50));
  console.log("PaymentStream:", paymentStreamAddress);
  console.log("AgentRegistry:", agentRegistryAddress);
  console.log("=".repeat(50));

  // Save deployment info
  const fs = require("fs");
  const deploymentInfo = {
    network: network.name,
    deployer: deployer.address,
    timestamp: new Date().toISOString(),
    contracts: {
      PaymentStream: paymentStreamAddress,
      AgentRegistry: agentRegistryAddress
    }
  };

  fs.writeFileSync(
    "./deployments/agentpay.json",
    JSON.stringify(deploymentInfo, null, 2)
  );
  console.log("\n💾 Deployment info saved to ./deployments/agentpay.json");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
