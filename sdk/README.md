# AgentPay SDK Documentation

Python SDK for Tempo L1 MPP (Machine Payments Protocol) streaming payments.

## Installation

```bash
pip install -e .
```

Or from source:
```bash
cd ~/agentpay
pip install -e ./sdk
```

## Quick Start

### 1. Setup Credentials

```bash
export TEMPO_PRIVATE_KEY="your_tempo_wallet_key"
export DEPLOYMENT_NETWORK="moderato"  # or "mainnet"
```

### 2. Basic Usage

```python
from agentpay_sdk import PaymentStream, BudgetGuard

# Initialize payment stream
stream = PaymentStream(
    network="moderato",
    private_key=os.getenv("TEMPO_PRIVATE_KEY")
)

# Set budget guard
guard = BudgetGuard(wallet_address="0xYourAgent")
guard.set_single_tx_limit(50.0)  # Max $50 per transaction
guard.set_monthly_limit(500.0)   # Max $500 per month

# Check budget before creating stream
try:
    guard.check_transaction_allowed(100.0)
    stream_id = stream.create_stream(
        recipient="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
        total_amount=100.0,  # USD
        rate_per_second=1.0   # $1/sec
    )
    stream.start_stream(stream_id)
    print(f"Stream active: {stream_id}")
except BudgetExceededError as e:
    print(f"Budget limit: {e}")
```

## API Reference

### TempoNetwork

Network configuration manager for Tempo L1.

```python
from agentpay_sdk import TempoNetwork

# Initialize with network name
tempo = TempoNetwork("moderato")

# Properties
tempo.name        # "moderato"
tempo.chain_id    # 42431
tempo.rpc         # "https://rpc.moderato.tempo.xyz"
tempo.explorer    # "https://explore.testnet.tempo.xyz"
tempo.currency    # "USD"
tempo.decimals    # 18

# Utility methods
tempo.format_amount(100.0)      # "$100.00 USD"
tempo.to_wei(50.0)             # 50000000000000000000
tempo.from_wei(wei_amount)      # 50.0
tempo.get_explorer_tx(tx_hash)  # "https://explore.../tx/0x..."
```

### PaymentStream

Manage streaming payments on Tempo MPP.

```python
from agentpay_sdk import PaymentStream

stream = PaymentStream(network="moderato", private_key=private_key)

# Create payment stream
stream_id = stream.create_stream(
    recipient="0x...",
    total_amount=100.0,      # USD
    rate_per_second=1.0,     # USD/sec
    sender="0x..."           # optional, defaults to private_key wallet
)

# Start streaming
stream.start_stream(stream_id)

# Check status
info = stream.get_stream_info(stream_id)
print(f"Claimed: ${info.claimed_amount:.2f}")
print(f"Remaining: ${info.remaining_amount:.2f}")

# Recipient claims payment
claimed = stream.claim(stream_id)
print(f"Claimed: ${claimed:.2f}")

# Sender stops stream & refunds
refunded = stream.refund(stream_id)
print(f"Refunded: ${refunded:.2f}")

# List all streams
all_streams = stream.list_streams(recipient="0x...")
```

### BudgetGuard

Spend limits & transaction validation.

```python
from agentpay_sdk import BudgetGuard

guard = BudgetGuard(wallet_address="0xYourAgent")

# Configure limits
guard.set_daily_limit(100.0)
guard.set_monthly_limit(500.0)
guard.set_single_tx_limit(50.0)
guard.set_currency("USD")

# Check if transaction is allowed
try:
    guard.check_transaction_allowed(25.0)
    # Proceed with payment
    stream.create_stream(...)
except BudgetExceededError as e:
    print(f"Blocked: {e}")
    print(f"Suggested max: ${e.suggested_max:.2f}")

# Get budget status
status = guard.get_budget_status()
print(f"Daily remaining: ${status['remaining']['daily']:.2f}")
print(f"Monthly usage: {status['usage_percent']['monthly']:.1f}%")

# Record completed transaction
guard.record_transaction(
    amount=25.0,
    tx_hash="0x...",
    description="AI agent payment"
)

# Get history
history = guard.get_transaction_history(limit=10)
for tx in history:
    print(f"${tx.amount:.2f} - {tx.timestamp}")
```

### Network Configuration

```python
from agentpay_sdk import TEMPO_NETWORKS

# Available networks
print(TEMPO_NETWORKS.keys())
# dict_keys(['mainnet', 'moderato', 'localnet'])

# Get network details
mainnet = TEMPO_NETWORKS['mainnet']
print(f"Chain ID: {mainnet['chain_id']}")  # 4217
print(f"RPC: {mainnet['rpc']}")            # https://rpc.tempo.xyz
print(f"Explorer: {mainnet['explorer']}")  # https://explore.tempo.xyz

# Custom RPC override
stream = PaymentStream(
    network="moderato",
    rpc_url="https://custom-rpc.example.com"
)
```

### Error Handling

```python
from agentpay_sdk import (
    AgentPayError,
    StreamError,
    ContractError,
    NetworkError,
    BudgetExceededError
)

try:
    stream.create_stream(...)
except BudgetExceededError as e:
    print(f"Budget exceeded: {e.limit_type}")
    print(f"Suggested max: ${e.suggested_max:.2f}")
except StreamError as e:
    print(f"Stream error: {e.message}")
except ContractError as e:
    print(f"Contract deploy failed: {e}")
    if e.tx_hash:
        print(f"TX: {e.tx_hash}")
except NetworkError as e:
    print(f"RPC error: {e}")
    print(f"Try different RPC: {e.rpc_url}")
except AgentPayError as e:
    print(f"SDK error: {e.code}")
```

## Advanced Usage

### Real-time Stream Monitoring

```python
import time
from agentpay_sdk import PaymentStream

stream = PaymentStream(network="moderato")
stream_id = stream.create_stream(
    recipient="0x...",
    total_amount=100.0,
    rate_per_second=1.0
)
stream.start_stream(stream_id)

# Monitor in real-time
while True:
    info = stream.get_stream_info(stream_id)
    print(f"[{time.strftime('%H:%M:%S')}] "
          f"Claimed: ${info.claimed_amount:.2f} / "
          f"Remaining: ${info.remaining_amount:.2f}")
    
    if info.remaining_amount <= 0:
        print("Stream completed!")
        break
    
    time.sleep(5)
```

### Budget-Aware Agent payments

```python
from agentpay_sdk import PaymentStream, BudgetGuard

def make_agent_payment(agent_address: str, duration_seconds: int, rate: float):
    """Create payment with budget enforcement"""
    
    guard = BudgetGuard(wallet_address="0xMyAgent")
    stream = PaymentStream(network="moderato")
    
    total_amount = duration_seconds * rate
    
    # Check if payment fits budget
    try:
        guard.check_transaction_allowed(total_amount)
    except BudgetExceededError:
        print(f"Cannot afford ${total_amount:.2f} payment")
        return None
    
    # Create and start stream
    stream_id = stream.create_stream(
        recipient=agent_address,
        total_amount=total_amount,
        rate_per_second=rate
    )
    stream.start_stream(stream_id)
    
    # Record in budget
    guard.record_transaction(
        amount=total_amount,
        description=f"Agent payment ({duration_seconds}s @ ${rate}/s)"
    )
    
    return stream_id

# Usage
stream_id = make_agent_payment("0x...", duration_seconds=60, rate=1.0)
```

### Multi-Agent Budget Pool

```python
from agentpay_sdk import BudgetGuard
from typing import List

class AgentBudgetPool:
    """Shared budget across multiple agents"""
    
    def __init__(self, pool_wallet: str, total_budget: float):
        self.guard = BudgetGuard(wallet_address=pool_wallet)
        self.guard.set_monthly_limit(total_budget)
        self.agent_streams: dict = {}
    
    def allocate_to_agent(self, agent_id: str, allocation: float):
        """Reserve budget for an agent"""
        remaining = self.guard.get_remaining_monthly()
        
        if allocation > remaining:
            raise BudgetExceededError(
                f"Insufficient pool budget: need ${allocation}, have ${remaining}"
            )
        
        self.agent_streams[agent_id] = {
            'allocation': allocation,
            'spent': 0.0
        }
    
    def create_stream_for_agent(self, agent_id: str, *args, **kwargs):
        """Create payment stream with pool budget check"""
        if agent_id not in self.agent_streams:
            raise ValueError(f"Agent {agent_id} not allocated")
        
        agent = self.agent_streams[agent_id]
        remaining_for_agent = agent['allocation'] - agent['spent']
        
        # Check budget
        self.guard.check_transaction_allowed(kwargs.get('total_amount', 0))
        
        # Create stream
        stream = PaymentStream(network="moderato")
        stream_id = stream.create_stream(*args, **kwargs)
        
        return stream_id, remaining_for_agent
```

## Testing

```python
import pytest
from agentpay_sdk import PaymentStream, BudgetGuard

def test_payment_stream():
    stream = PaymentStream(network="localnet")
    stream_id = stream.create_stream(
        recipient="0x...",
        total_amount=50.0,
        rate_per_second=0.5
    )
    assert stream_id.startswith("stream_")
    
    stream.start_stream(stream_id)
    info = stream.get_stream_info(stream_id)
    assert info.status == "active"

def test_budget_guard():
    guard = BudgetGuard(wallet_address="0xTest")
    guard.set_single_tx_limit(25.0)
    
    # Should pass
    assert guard.check_transaction_allowed(15.0)
    
    # Should fail
    with pytest.raises(BudgetExceededError):
        guard.check_transaction_allowed(30.0)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

## Configuration

### Environment Variables

```bash
# Required
export TEMPO_PRIVATE_KEY="0x..."

# Optional
export DEPLOYMENT_NETWORK="moderato"  # mainnet, moderato, localnet
export HERMES_HOME="/home/user/.hermes"  # For BudgetGuard storage
```

### Profile-Aware Storage

BudgetGuard uses `HERMES_HOME` environment variable for SQLite database:

```python
# With HERMES_HOME=/home/user/profile1
# Database path: /home/user/profile1/budget.db

# Without HERMES_HOME
# Database path: ~/.hermes/budget.db
```

This allows multiple Hermes profiles to have independent budgets.

## Troubleshooting

### Issue: "Invalid private key"

**Solution:** Ensure private key is in correct format (0x-prefixed hex string).

```python
from eth_account import Account
account = Account.from_key("0x...")  # Should not raise
```

### Issue: "Network connection failed"

**Solution:** Check RPC endpoint availability.

```python
from agentpay_sdk import TempoNetwork

tempo = TempoNetwork("moderato")
import requests
response = requests.post(tempo.rpc, json={"jsonrpc": "2.0", "method": "eth_blockNumber"})
print(response.json())  # Should return block number
```

### Issue: "Budget exceeded for small amount"

**Solution:** Reset budget for testing.

```python
guard = BudgetGuard(wallet_address="0xTest")
guard.reset_budget(preserve_config=True)  # Keep limits, clear transactions
```

## License

MIT License - see [LICENSE](../LICENSE) file for details

## Support

- Docs: https://docs.tempo.xyz
- Explorer: https://explore.testnet.tempo.xyz
- SDK Issues: https://github.com/eidolon-agent/agentpay/issues
