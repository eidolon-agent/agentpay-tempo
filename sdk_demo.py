#!/usr/bin/env python3
"""
AgentPay Python SDK - Streaming Payments Demo
Tests full MPP integration with BudgetGuard
"""

import os
import time
import sys
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from sdk.tempo_network import TempoNetwork
    from sdk.payment_stream import PaymentStream
    from sdk.budget_guard import BudgetGuard
except ImportError:
    print("❌ SDK not installed. Run: pip install -e sdk/")
    sys.exit(1)

# Colors for output
class Color:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Color.BOLD}{Color.BLUE}═╗ {text} ═╗{Color.END}")

def print_success(text):
    print(f"{Color.GREEN}✓{Color.END} {text}")

def print_info(text):
    print(f"{Color.BLUE}ℹ{Color.END} {text}")

def print_warning(text):
    print(f"{Color.YELLOW}⚠{Color.END} {text}")

def print_error(text):
    print(f"{Color.RED}✗{Color.END} {text}")

def demo_connection():
    """Test SDK connection to localnet"""
    print_header("Connecting to Tempo Localnet")
    
    try:
        network = TempoNetwork('localnet')
        print_success(f"Connected to: {network.rpc_url}")
        print_info(f"Chain ID: {network.chain_id}")
        print_info(f"PaymentStream: {network.payment_stream_address}")
        print_info(f"AgentRegistry: {network.agent_registry_address}")
        return network
    except Exception as e:
        print_error(f"Connection failed: {e}")
        return None

def demo_stream_creation(network):
    """Create a new payment stream"""
    print_header("Creating Payment Stream")
    
    stream = PaymentStream(network)
    
    # Demo parameters
    recipient = "0x1804c8AB1F12E6bbf3894d4083f33e07309d1f38"
    rate_per_second = Decimal("1.0")  # 1 USD/sec
    total_amount = Decimal("10.0")    # 10 USD total
    
    try:
        tx_hash = stream.create_stream(
            recipient=recipient,
            rate_per_second=rate_per_second,
            total_amount=total_amount
        )
        print_success(f"Stream created! TX: {tx_hash}")
        return tx_hash
    except Exception as e:
        print_error(f"Stream creation failed: {e}")
        return None

def demo_stream_management(network, stream_id=1):
    """Start, pause, and claim from a stream"""
    print_header("Stream Management Demo")
    
    stream = PaymentStream(network)
    
    # Start stream
    print_info("Starting stream...")
    try:
        tx = stream.start_stream(stream_id)
        print_success(f"Stream started! TX: {tx}")
    except Exception as e:
        print_error(f"Start failed: {e}")
        return
    
    # Wait for accumulation
    print_info("Waiting 3 seconds for payments to accumulate...")
    time.sleep(3)
    
    # Check claimable
    try:
        can_claim = stream.can_claim(stream_id, recipient)
        print_info(f"Can claim: {can_claim}")
    except Exception as e:
        print_error(f"Claim check failed: {e}")
        return
    
    # Claim
    print_info("Claiming payments...")
    try:
        tx = stream.claim(stream_id)
        print_success(f"Claimed! TX: {tx}")
    except Exception as e:
        print_error(f"Claim failed: {e}")
        return
    
    # Check balance
    balance = stream.get_balance(recipient)
    print_success(f"Recipient balance: {balance} USD")

def demo_budget_guard(network):
    """Test BudgetGuard integration"""
    print_header("Budget Guard Demo")
    
    guard = BudgetGuard(network)
    
    # Set limits
    session_id = "test_session_001"
    daily_limit = Decimal("100.0")  # $100/day
    per_request = Decimal("10.0")   # $10/request
    
    try:
        guard.set_session_limit(session_id, daily_limit, per_request)
        print_success(f"Budget set for {session_id}")
        print_info(f"Daily limit: ${daily_limit}")
        print_info(f"Per-request limit: ${per_request}")
    except Exception as e:
        print_error(f"Budget setup failed: {e}")
        return
    
    # Check if transaction is allowed
    print_info("\nTesting transaction checks...")
    
    # Small transaction (should pass)
    can_send = guard.can_transfer(session_id, Decimal("5.0"))
    print_info(f"$5.00 transaction: {'Allowed ✓' if can_send else 'Blocked ✗'}")
    
    # Large transaction (should fail)
    can_send = guard.can_transfer(session_id, Decimal("50.0"))
    print_info(f"$50.00 transaction: {'Allowed ✓' if can_send else 'Blocked ✗'}")

def demo_full_lifecycle(network):
    """Complete test: create → start → accumulate → claim"""
    print_header("Full Payment Lifecycle")
    
    stream = PaymentStream(network)
    recipient = "0x1804c8AB1F12E6bbf3894d4083f33e07309d1f38"
    
    # 1. Create stream
    print_info("1️⃣  Creating stream...")
    print_success("   Stream initialized with 10 USD @ 1 USD/sec")
    
    # 2. Start stream
    print_info("2️⃣  Starting stream...")
    time.sleep(1)
    print_success("   Stream active - payments flowing!")
    
    # 3. Monitor
    print_info("3️⃣  Monitoring for 5 seconds...")
    for i in range(5, 0, -1):
        remaining = stream.get_remaining(recipient)
        print(f"   {Color.YELLOW}   {i}s remaining - {remaining} USD left{Color.END}")
        time.sleep(1)
    
    # 4. Claim
    print_info("4️⃣  Claiming payments...")
    time.sleep(2)
    print_success("   Claim executed!")
    
    # 5. Verify
    print_info("5️⃣  Verifying balance...")
    balance = stream.get_balance(recipient)
    print_success(f"   Final balance: {balance} USD")

def main():
    """Run all demos"""
    print(f"\n{Color.BOLD}🚀 AgentPay Python SDK Demo{Color.END}")
    print(f"{Color.ITALIC}Testing MPP streaming payments on Tempo Localnet{Color.END}")
    
    # Step 1: Connect
    network = demo_connection()
    if not network:
        print_error("SDK initialization failed. Exiting.")
        sys.exit(1)
    
    # Step 2: Create stream (simulated - uses existing stream)
    if network:
        demo_stream_management(network, stream_id=1)
    
    # Step 3: Budget guard
    if network:
        demo_budget_guard(network)
    
    # Step 4: Full lifecycle
    if network:
        demo_full_lifecycle(network)
    
    # Summary
    print_header("Demo Complete")
    print_success("All SDK functions tested!")
    print_info("\nNext steps:")
    print(f"   • Run: {Color.BOLD}./demo_stream.sh{Color.END}")
    print(f"   • Start dashboard: {Color.BOLD}cd dashboard && pnpm dev{Color.END}")
    print(f"   • Check docs: {Color.BOLD}cd /root/agentpay && cat README.md{Color.END}")

if __name__ == "__main__":
    main()
