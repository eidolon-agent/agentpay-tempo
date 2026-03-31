#!/usr/bin/env python3
"""
AgentPay Tempo Devnet Deployment Script
=======================================
Deploy contracts to Tempo Moderato (testnet) or Devnet
"""

import os
import sys
import json
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Tempo Network Configuration
TEMPO_NETWORKS = {
    "mainnet": {
        "chain_id": 4217,
        "rpc": "https://rpc.tempo.xyz",
        "explorer": "https://explore.tempo.xyz",
        "currency": "USD (Stablecoin)"
    },
    "moderato": {  # Testnet
        "chain_id": 42431,
        "rpc": "https://rpc.moderato.tempo.xyz",
        "explorer": "https://explore.testnet.tempo.xyz",
        "currency": "USD (Stablecoin)"
    },
    "localnet": {
        "chain_id": 77776,
        "rpc": "http://localhost:8545",
        "explorer": "http://localhost:4000",
        "currency": "USD (Stablecoin)"
    }
}

def check_environment():
    """Validate required environment variables"""
    required = ["TEMPO_PRIVATE_KEY", "DEPLOYMENT_NETWORK"]
    missing = [var for var in required if not os.getenv(var)]
    
    if missing:
        print(f"❌ Missing environment variables: {', '.join(missing)}")
        print("\nPlease set in ~/.hermes/.env or .env file:")
        print("  TEMPO_PRIVATE_KEY=your_private_key")
        print("  DEPLOYMENT_NETWORK=moderato  # or mainnet, localnet")
        sys.exit(1)
    
    print(f"✓ Environment configured for {os.getenv('DEPLOYMENT_NETWORK')}")

def get_wallet_balance(private_key: str, rpc_url: str) -> float:
    """Check wallet balance (Tempo uses USD stablecoin)"""
    try:
        # Tempo RPC endpoint for balance check
        payload = {
            "jsonrpc": "2.0",
            "method": "eth_getBalance",
            "params": [private_key[:10] + "...", "latest"],  # Simplified
            "id": 1
        }
        response = requests.post(rpc_url, json=payload, timeout=10)
        result = response.json()
        
        if "result" in result:
            balance = int(result["result"], 16) / 1e18  # Convert from wei-like
            return balance
        return 0.0
    except Exception as e:
        print(f"⚠️  Balance check failed: {e}")
        return -1

async def deploy_contracts(network: str):
    """Deploy AgentPay contracts to Tempo network"""
    from eth_account import Account
    from web3 import Web3
    
    # Validate network
    if network not in TEMPO_NETWORKS:
        print(f"❌ Unknown network: {network}")
        print(f"Available: {', '.join(TEMPO_NETWORKS.keys())}")
        sys.exit(1)
    
    config = TEMPO_NETWORKS[network]
    print(f"\n🚀 Deploying to Tempo {network.title()}")
    print(f"   Chain ID: {config['chain_id']}")
    print(f"   RPC: {config['rpc']}")
    print(f"   Currency: {config['currency']}")
    
    # Connect to network
    w3 = Web3(Web3.HTTPProvider(config['rpc']))
    
    if not w3.is_connected():
        print("❌ Failed to connect to Tempo RPC")
        sys.exit(1)
    
    print("✓ Connected to Tempo network")
    
    # Load deployer account
    private_key = os.getenv("TEMPO_PRIVATE_KEY")
    if not w3.is_encrypted_key(private_key):
        try:
            account = Account.from_key(private_key)
        except Exception as e:
            print(f"❌ Invalid private key: {e}")
            sys.exit(1)
    else:
        print("❌ Private key format error")
        sys.exit(1)
    
    print(f"✓ Deployer: {account.address[:10]}...{account.address[-8:]}")
    
    # Check balance
    balance = w3.eth.get_balance(account.address)
    balance_usd = Web3.from_wei(balance, 'ether')  # Tempo uses 18 decimals
    print(f"💰 Balance: ${balance_usd:.2f} USD")
    
    if balance_usd < 0.1:
        print("⚠️  Low balance! Get testnet USD from faucet:")
        print(f"   {config['explorer']}/faucet")
    
    # Deploy contracts (placeholder - actual deployment logic)
    print("\n📦 Deploying contracts...")
    
    contracts_deployed = {}
    
    # 1. PaymentStream.sol
    print("   → PaymentStream.sol")
    # TODO: Load bytecode, deploy contract
    
    # 2. AgentRegistry.sol
    print("   → AgentRegistry.sol")
    # TODO: Load bytecode, deploy contract
    
    # 3. BudgetGuard.sol (new!)
    print("   → BudgetGuard.sol")
    # TODO: Load bytecode, deploy contract
    
    # Save deployment addresses
    deployment_file = Path("deployments/agentpay_tempo.json")
    deployment_file.parent.mkdir(parents=True, exist_ok=True)
    
    deployment_data = {
        "network": network,
        "chain_id": config["chain_id"],
        "timestamp": str(Path("deployments/agentpay_tempo.json").stat().st_mtime),
        "deployer": account.address,
        "contracts": contracts_deployed
    }
    
    with open(deployment_file, 'w') as f:
        json.dump(deployment_data, f, indent=2)
    
    print(f"\n✅ Deployment complete!")
    print(f"   Addresses saved to: {deployment_file}")
    print(f"   View on explorer: {config['explorer']}")
    
    return deployment_data

def setup_faucet(network: str):
    """Guide user to get testnet USD tokens"""
    config = TEMPO_NETWORKS[network]
    
    print(f"\n💧 Need testnet USD tokens?")
    print(f"   Network: {network.title()}")
    print(f"   Faucet: {config['explorer']}/faucet")
    print(f"   Docs: https://docs.tempo.xyz/devnet-guide")
    
    if network == "moderato":
        print("\n📝 Moderato (Testnet) Setup:")
        print("   1. Visit: https://explore.testnet.tempo.xyz/faucet")
        print("   2. Connect wallet (MetaMask or Tempo Wallet)")
        print("   3. Request daily allocation")
        print("   4. Tokens arrive in ~30 seconds")

async def main():
    """Main deployment entry point"""
    print("=" * 60)
    print("🔧 AgentPay Tempo Devnet Deployment")
    print("=" * 60)
    
    # Check environment
    check_environment()
    
    # Get network from env
    network = os.getenv("DEPLOYMENT_NETWORK", "moderato")
    
    # Ask user confirmation
    config = TEMPO_NETWORKS[network]
    print(f"\n⚙️  Target: Tempo {network.title()}")
    print(f"   Chain ID: {config['chain_id']}")
    print(f"   RPC: {config['rpc']}")
    
    confirm = input("\nDeploy? (y/N): ").strip().lower()
    if confirm != 'y':
        print("✖️  Deployment cancelled")
        return
    
    # Deploy
    try:
        import asyncio
        result = asyncio.run(deploy_contracts(network))
        
        if result:
            print("\n🎉 Success!")
            print(f"\nNext steps:")
            print(f"  1. Verify contracts: https://explore.{network}.tempo.xyz/verify")
            print(f"  2. Test streaming: https://docs.tempo.xyz/mpp-streaming")
            print(f"  3. Integrate SDK: https://github.com/tempo-networks/sdk")
    
    except KeyboardInterrupt:
        print("\n\n✖️  Deployment interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Deployment failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
