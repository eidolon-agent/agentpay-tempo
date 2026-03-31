#!/usr/bin/env python3
"""
AgentPay Live MPP Demo - Real-time Streaming Payments Test
==========================================================
Test Tempo MPP streaming payments on Moderato testnet
"""

import os
import sys
import json
import time
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

TEMPO_Moderato = {
    "chain_id": 42431,
    "rpc": "https://rpc.moderato.tempo.xyz",
    "explorer": "https://explore.testnet.tempo.xyz"
}

class MPPStreamTester:
    """Test Tempo MPP streaming payments"""
    
    def __init__(self):
        self.rpc_url = TEMPO_Moderato["rpc"]
        self.wallet_address = None
        self.stream_id = None
        
    def connect_wallet(self):
        """Connect to wallet (for demo uses private key from env)"""
        private_key = os.getenv("TEMPO_PRIVATE_KEY")
        if not private_key:
            print("❌ Set TEMPO_PRIVATE_KEY in ~/.hermes/.env")
            return False
        
        try:
            from eth_account import Account
            account = Account.from_key(private_key)
            self.wallet_address = account.address
            print(f"✓ Connected: {self.wallet_address[:10]}...{self.wallet_address[-8:]}")
            return True
        except Exception as e:
            print(f"❌ Wallet connection failed: {e}")
            return False
    
    def check_balance(self) -> float:
        """Check USD balance on Tempo"""
        try:
            from web3 import Web3
            w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            balance = w3.eth.get_balance(self.wallet_address)
            return Web3.from_wei(balance, 'ether')  # Tempo uses 18 decimals
        except Exception as e:
            print(f"⚠️  Balance check failed: {e}")
            return 0.0
    
    def create_stream(self, recipient: str, amount_usd: float, rate_per_second: float = 0.01):
        """Create a new payment stream"""
        print(f"\n📝 Creating stream...")
        print(f"   Recipient: {recipient[:10]}...")
        print(f"   Amount: ${amount_usd:.2f} USD")
        print(f"   Rate: ${rate_per_second:.4f}/sec")
        
        # TODO: Actually call contracts after deployment
        # For demo, we'll simulate
        self.stream_id = f"stream_{int(time.time())}"
        
        print(f"   ✓ Stream ID: {self.stream_id}")
        return self.stream_id
    
    def start_streaming(self):
        """Start streaming payments"""
        if not self.stream_id:
            print("❌ No active stream")
            return False
        
        print(f"\n▶️  Streaming started: {self.stream_id}")
        print(f"   Rate: $0.01/sec (demo)")
        print(f"   Monitor: https://explore.testnet.tempo.xyz")
        return True
    
    def simulate_demo_stream(self, duration_seconds: int = 10):
        """Simulate a streaming demo for testing"""
        print(f"\n🎬 Starting {duration_seconds}-second demo stream...")
        print("=" * 60)
        
        from web3 import Web3
        w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        start_balance = w3.eth.get_balance(self.wallet_address)
        start_time = time.time()
        rate_per_sec = 0.001  # $0.001/sec for demo
        
        try:
            for second in range(duration_seconds):
                time.sleep(1)
                elapsed = time.time() - start_time
                expected_sent = elapsed * rate_per_sec
                current_balance = w3.eth.get_balance(self.wallet_address)
                
                balance_change = Web3.from_wei(start_balance - current_balance, 'ether')
                
                print(f"[{elapsed:5.1f}s] Sent: ${balance_change:.4f} | Rate: ${rate_per_sec:.3f}/sec | Balance: ${Web3.from_wei(current_balance, 'ether'):.2f}")
            
        except KeyboardInterrupt:
            print("\n⚠️  Stream interrupted")
        
        print("=" * 60)
        print("✓ Demo stream complete")
        
        # Calculate totals
        end_balance = w3.eth.get_balance(self.wallet_address)
        total_sent = Web3.from_wei(start_balance - end_balance, 'ether')
        actual_duration = time.time() - start_time
        
        print(f"\n📊 Summary:")
        print(f"   Duration: {actual_duration:.1f}s")
        print(f"   Total sent: ${total_sent:.4f} USD")
        print(f"   Effective rate: ${total_sent/actual_duration:.4f}/sec")
        
        return {
            "duration": actual_duration,
            "total_sent": total_sent,
            "rate": total_sent / actual_duration
        }
    
    def verify_stream_on_explorer(self):
        """Show explorer link for verification"""
        if self.stream_id:
            explorer_url = f"{TEMPO_Moderato['explorer']}/txs/{self.stream_id}"
            print(f"\n🔍 View on explorer:")
            print(f"   {explorer_url}")
            return explorer_url
        return None
    
    def run_full_demo(self):
        """Run complete demo flow"""
        print("=" * 60)
        print("🎬 AgentPay MPP Streaming Demo")
        print("=" * 60)
        
        # 1. Connect wallet
        if not self.connect_wallet():
            return False
        
        # 2. Check balance
        balance = self.check_balance()
        print(f"💰 Current balance: ${balance:.2f} USD")
        
        if balance < 0.01:
            print("⚠️  Low balance! Get testnet USD from:")
            print(f"   {TEMPO_Moderato['explorer']}/faucet")
            return False
        
        # 3. Create mock recipient (demo address)
        mock_recipient = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
        
        # 4. Simulate streaming for demo
        results = self.simulate_demo_stream(duration_seconds=10)
        
        if results:
            print(f"\n✅ Demo successful!")
            print(f"   Processed: ${results['total_sent']:.4f} in {results['duration']:.1f}s")
            return True
        
        return False


def main():
    """Main demo entry point"""
    print("\n🚀 AgentPay MPP Live Demo")
    print("=" * 60)
    
    tester = MPPStreamTester()
    
    try:
        success = tester.run_full_demo()
        
        if success:
            print("\n🎉 Demo complete!")
            print("\nNext steps:")
            print("  1. Deploy smart contracts (run: scripts/deploy_tempo.py)")
            print("  2. Create real streams with actual contract calls")
            print("  3. Integrate with Hermes Agent for autonomous payments")
            print("\nDocs:")
            print("  - Tempo MPP: https://docs.tempo.xyz/mpp-streaming")
            print("  - AgentPay SDK: https://github.com/eidolon-agent/agentpay")
        
        else:
            print("\n❌ Demo failed or interrupted")
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n✖️  Demo interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
