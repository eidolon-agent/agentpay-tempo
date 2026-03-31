// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script, console} from "forge-std/Script.sol";
import {PaymentStream} from "../src/PaymentStream.sol";
import {AgentRegistry} from "../src/AgentRegistry.sol";

contract DeployAgentPay is Script {
    function run() external {
        uint256 deployerPrivateKey = vm.envUint("TEMPO_PRIVATE_KEY");
        
        console.log("Deploying AgentPay to Tempo Moderato...");
        console.log("Deployer:", vm.toString(msg.sender));
        
        vm.startBroadcast(deployerPrivateKey);
        
        // Deploy PaymentStream
        PaymentStream paymentStream = new PaymentStream();
        console.log("");
        console.log("PaymentStream deployed at:", address(paymentStream));
        
        // Deploy AgentRegistry
        AgentRegistry agentRegistry = new AgentRegistry();
        console.log("AgentRegistry deployed at:", address(agentRegistry));
        
        vm.stopBroadcast();
        
        console.log("");
        console.log("========================================");
        console.log("IMPORTANT: Save these addresses!");
        console.log("========================================");
        console.log("PaymentStream:", address(paymentStream));
        console.log("AgentRegistry:", address(agentRegistry));
        console.log("");
        console.log("Network: Tempo Moderato (Testnet)");
        console.log("Chain ID: 42431");
        console.log("Explorer: https://explore.testnet.tempo.xyz");
        console.log("========================================");
    }
}
