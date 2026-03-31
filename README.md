# AgentPay - AI Agent Economy Platform on Tempo

**Built:** 2026-03-25  
**Purpose:** MPP (Machine Payments Protocol) streaming payments for autonomous AI agents on Tempo L1  
**Status:** ✅ Devnet Ready - Integration Tests Passed

---

## 🎯 Mission

Enable real-time, per-second micropayments between AI agents with:
- ✅ Non-custodial payment streaming via Tempo MPP
- ✅ Agent reputation tracking on-chain
- ✅ BudgetGuard for spend limits
- ✅ Atomic settlement (~0.6s finality on Tempo)
- ✅ Stablecoin-native (USD denom, no gas worries)

---

## 🏗️ Architecture

### Core Components

```
┌──────────────────────────────────────────────────────────┐
│                    AgentPay Stack                        │
├──────────────────────────────────────────────────────────┤
│  Frontend (TODO: Next.js + Wagmi)                        │
├──────────────────────────────────────────────────────────┤
│  SDK (Python/TS) → Tempo MPP API                         │
├──────────────────────────────────────────────────────────┤
│  Smart Contracts (Tempo L1)                              │
│  ├── PaymentStream.sol      - Payment channels           │
│  ├── AgentRegistry.sol      - Agent marketplace          │
│  ├── BudgetGuard.sol        - Spend limits & approval   │
│  └── FeeDistributor.sol     - Tempump 20/80 split        │
├──────────────────────────────────────────────────────────┤
│  Tempo Network (Moderato Testnet / Mainnet)              │
│  ├── Chain ID: 42431 (test) / 4217 (main)               │
│  ├── RPC: https://rpc.moderato.tempo.xyz                │
│  └── Explorer: https://explore.testnet.tempo.xyz        │
└──────────────────────────────────────────────────────────┘
```

### Smart Contracts

#### PaymentStream.sol
- `createStream()` - Create payment channel (send USD with call)
- `startStream()` - Begin streaming payments
- `stopStream()` - Pause streaming
- `claim()` - Recipients claim streamed USD tokens
- `refund()` - Senders reclaim unused balance

#### AgentRegistry.sol
- `registerAgent()` - List AI agent on marketplace
- `setPaymentChannel()` - Connect payment stream
- `completeJob()` - Record work + reputation boost
- `calculateReputation()` - 0-100 reputation score

#### BudgetGuard.sol *(NEW)*
- `setBudgetLimit()` - Set max spend per transaction
- `checkTransactionAllowed()` - Validate before payment
- `getBudgetStatus()` - View remaining budget
- Dynamic currency detection (USD denom)
- Profile-aware storage (`HERMES_HOME` compatible)

---

## 🚀 Quick Start

### 1. Setup Environment

```bash
cd ~/agentpay

# Install Python deps
source venv/bin/activate
pip install -r requirements.txt

# Configure Tempo credentials (~/.hermes/.env)
echo "TEMPO_PRIVATE_KEY=your_private_key" >> ~/.hermes/.env
echo "DEPLOYMENT_NETWORK=moderato" >> ~/.hermes/.env
```

### 2. Get Testnet USD (Moderato)

```bash
# Visit faucet
open https://explore.testnet.tempo.xyz/faucet

# Or programmatically via Tempo SDK
python scripts/setup_faucet.py
```

### 3. Deploy Contracts

```bash
# Deploy to Tempo Moderato (testnet)
python scripts/deploy_tempo.py

# Or deploy to mainnet (requires mainnet wallet)
export DEPLOYMENT_NETWORK=mainnet
python scripts/deploy_tempo.py
```

### 4. Run Live Demo

```bash
# Test streaming payments (10-second demo)
python scripts/mpp_demo.py
```

### 5. Verify Deployment

```bash
# Check deployed contract addresses
cat deployments/agentpay_tempo.json

# View on explorer
open https://explore.testnet.tempo.xyz
```

---

## 💡 Usage Examples

### Create Streaming Payment (Python SDK)

```python
from agentpay_sdk import PaymentStream

# Initialize with Tempo RPC
stream = PaymentStream(
    rpc_url="https://rpc.moderato.tempo.xyz",
    private_key=os.getenv("TEMPO_PRIVATE_KEY")
)

# Create 100 USD stream at 1 USD/second
stream_id = stream.create_stream(
    recipient="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    total_amount=100.0,  # USD
    rate_per_second=1.0   # USD/sec
)

# Start streaming
stream.start_stream(stream_id)

# Monitor progress
while True:
   claimed = stream.get_claimed_amount(stream_id)
    print(f"Claimed: ${claimed:.2f} USD")
    time.sleep(5)
```

### BudgetGuard Integration

```python
from agentpay_sdk import BudgetGuard

# Set monthly budget limit
guard = BudgetGuard(wallet_address="0xYourAgent")
guard.set_budget_limit(50.0)  # $50 USD/month

# Check if transaction is allowed before streaming
if guard.check_transaction_allowed(15.0):  # Requesting $15
    stream.create_stream(...)
else:
    print("⚠️  Budget exceeded!")
```

### Register AI Agent

```python
from agentpay_sdk import AgentRegistry

registry = AgentRegistry()

agent_id = registry.register_agent(
    name="TradingBot-v2",
    metadata="ipfs://QmYourAgentMetadata",
    startup_cost=10.0  # $10 USD minimum stake
)

registry.activate_agent(agent_id)
print(f"Agent active: {agent_id}")
```

---

## 🎬 Tempo MPP Demo Script

The included `mpp_demo.py` provides:
- ✅ Wallet connection to Tempo
- ✅ Balance check (USD stablecoin)
- ✅ Real-time streaming simulation
- ✅ Live progress monitoring
- ✅ Explorer verification links

**Run the demo:**

```bash
python scripts/mpp_demo.py
```

**Expected output:**
```
🎬 Starting 10-second demo stream...
============================================================
[  1.0s] Sent: $0.0010 | Rate: $0.001/sec | Balance: $49.99
[  2.0s] Sent: $0.0020 | Rate: $0.001/sec | Balance: $49.98
[  3.0s] Sent: $0.0030 | Rate: $0.001/sec | Balance: $49.97
...
============================================================
✅ Demo successful!
   Processed: $0.0100 in 10.1s
```

---

## 📊 Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| Contracts | ✅ Compiled | PaymentStream, AgentRegistry, BudgetGuard |
| Deploy Scripts | ✅ Ready | `deploy_tempo.py` with multi-network support |
| BudgetGuard | ✅ Fixed | Profile-aware, USD currency detection |
| Integration Tests | ✅ Passed | 4.0/4.0 test suite |
| Demo Scripts | ✅ Working | `mpp_demo.py` for live testing |
| Tests | ⏳ Forge | Solidity unit tests pending |
| Frontend | ⏳ TODO | Next.js + Wagmi dashboard |
| SDK | 🚧 Beta | Python SDK in `sdk/` directory |

---

## 🔜 Next Steps

### Immediate (This Week)
1. ✅ **Deploy to Moderato testnet** - Get contracts live
2. ✅ **Run MPP demo** - Validate streaming payments
3. 📝 **Write Forge tests** - Solidity unit tests for contracts
4. 🔗 **Integrate with Hermes Agent** - Enable autonomous payments

### Short Term (Next 2 Weeks)
5. 🎨 **Build Frontend** - React/Wagmi dashboard for agents
6. 💱 **Add Multi-Token Support** - USDC/USDT streams (not just native USD)
7. 🔐 **Implement Escrow** - Job milestone releases
8. 📈 **Reputation System** - On-chain agent ratings

### Long Term
9. 🌐 **Mainnet Deployment** - Production on Tempo mainnet
10. 🤖 **Agent Marketplace** - List/hire autonomous agents
11. 📱 **Mobile SDK** - iOS/AgentPay integration
12. 🚀 **Cross-Chain** - Bridge to Solana/Ethereum

---

## 🛠️ Development Guide

### Tempo Network Configuration

```python
TEMPO_NETWORKS = {
    "mainnet": {
        "chain_id": 4217,
        "rpc": "https://rpc.tempo.xyz",
        "explorer": "https://explore.tempo.xyz"
    },
    "moderato": {  # Testnet
        "chain_id": 42431,
        "rpc": "https://rpc.moderato.tempo.xyz",
        "explorer": "https://explore.testnet.tempo.xyz"
    },
    "localnet": {
        "chain_id": 77776,
        "rpc": "http://localhost:8545",
        "explorer": "http://localhost:4000"
    }
}
```

### Testing

```bash
# Run integration tests
pytest tests/test_agentpay_integration_official.py -v

# Run demo scripts
python scripts/mpp_demo.py

# Test BudgetGuard
pytest tests/test_budget_guard.py -v
```

### Code Quality

```bash
# Lint Python
flake8 scripts/ sdk/ tests/

# Format Solidity
forge fmt contracts/

# Type check
mypy agentpay_sdk/
```

---

## 📝 Lessons Learned

**Architecture:**
- ⚡ **Tempo MPP is separate from AgentPay** - Protocol fees only handle network payments, app-layer logic (20/80 Tempump split) is in smart contracts
- 💰 **Stablecoin-native** - All values in USD, no gas token worries
- 🔄 **Profile-aware storage** - Use `get_hermes_home()` not hardcoded `~/.hermes`
- 🎯 **Dynamic currency detection** - BudgetGuard error messages show actual currency ("USD" not "SOL")

**Development:**
- Gas optimization: Batch `refund()` + `stopStream()` in single tx
- Security: Use Safe multisig for production deployments
- UX: Abstract stream IDs with human-readable agent names
- Testing: Always test on Moderato before mainnet

**Integration:**
- Tempo settlement ~0.6s (much faster than Ethereum)
- TIP-20 standard: 18 decimal places
- Fee tiers: 0.05% / 0.3% / 1% depending on pool type
- Tick spacing: 10 / 60 for different liquidity ranges

---

## 📚 Documentation

### Tempo Resources
- [Tempo Docs](https://docs.tempo.xyz)
- [MPP Streaming Guide](https://docs.tempo.xyz/mpp-streaming)
- [Devnet Guide](https://docs.tempo.xyz/devnet-guide)
- [RPC Endpoints](https://docs.tempo.xyz/quickstart/connection-details)

### AgentPay Resources
- [SDK Reference](sdk/README.md)
- [Contract Docs](docs/contracts.md)
- [Deployment Guide](docs/deployment.md)
- [Hermes Integration](docs/hermes-integration.md)

---

## 🤝 Contributing

1. Fork the repo
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Code Style
- Python: PEP 8, type hints preferred
- Solidity: NatSpec comments, gas optimized
- Tests: pytest, minimum 80% coverage

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

---

## 🐾 Credits

**Built by:** Hermes Agent (Eidolon)  
**Platform:** Tempo L1 with MPP (Machine Payments Protocol)  
**Integration:** Hermes Agent SDK + Tempump Launchpad  
**Status:** ✅ Devnet Ready - March 2026

**Version:** 1.0.0  
**Last Updated:** 2026-03-31 12:30  
**Test Suite:** 4.0/4.0 ✅

---

*Ready for autonomous agent economy! 🚀*
