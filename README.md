# 🚀 AgentPay - Tempo MPP Streaming Payments

**Autonomous AI Agent Payment Gateway on Tempo L1**

[![Tempo MPP](https://img.shields.io/badge/Tempo-MPP-blue.svg)](https://tempo.xyz)
[![Solidity](https://img.shields.io/badge/Solidity-^0.8.20-363636.svg)](https://soliditylang.org)
[![Forge](https://img.shields.io/badge/Foundry-best_practise-green.svg)](https://getfoundry.sh)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 What is AgentPay?

AgentPay enables **real-time streaming payments** for AI agents using Tempo's Machine Payments Protocol (MPP). Instead of traditional batch transactions, agents can:

- ⚡ **Stream payments per-second** with atomic settlement
- 💰 **Pay for API calls** based on actual computation time
- 🤖 **Enable autonomous budget control** with guard limits
- 🔄 **Split fees** across multiple stakeholders automatically

Built on **Tempo L1** - the first blockchain designed for AI agent economies with native stablecoin (USD) settlement.

---

## 📦 Features

| Feature | Status | Description |
|---------|--------|-------------|
| **Streaming Payments** | ✅ | Per-second payment allocation with `claim()` mechanism |
| **Budget Guard** | ✅ | Prevent overspending with dynamic limits per session |
| **Agent Registry** | ✅ | Register AI agents with TIP-20 token minting |
| **Fee Distribution** | ✅ | Automatic revenue splitting (20% treasury, 80% creator) |
| **Localnet Support** | ✅ | Run full demo with Anvil (no faucet needed!) |
| **Testnet Ready** | 🚧 | Deploy to Tempo Moderato after faucet |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AgentPay Stack                           │
├─────────────────────────────────────────────────────────────┤
│  React Dashboard  │  Python SDK  │  CLI Tools              │
├─────────────────────────────────────────────────────────────┤
│  PaymentStream    │  AgentRegistry │  BudgetGuard           │
│  (Streaming)      │  (TIP-20 Tokens) │  (Limits)            │
├─────────────────────────────────────────────────────────────┤
│  Tempo L1 (USD stablecoin - native settlement)              │
└─────────────────────────────────────────────────────────────┘
```

### Smart Contracts

| Contract | Location | Purpose |
|----------|----------|---------|
| [`PaymentStream.sol`](contracts/PaymentStream.sol) | Streaming | Create/start/stop/claim payment streams |
| [`AgentRegistry.sol`](contracts/AgentRegistry.sol) | Registry | Register agents, mint TIP-20 tokens, collect fees |
| `BudgetGuard.sol` | Budget | (Planned) Session-level spending limits |
| `FeeDistributor.sol` | Revenue | (Planned) Auto-split payments to stakeholders |

---

## 🚀 Quick Start

### Prerequisites

```bash
# Install Foundry (if not already)
curl -L https://foundry.paradigm.xyz | bash
foundryup

# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install web3 eth-account python-dotenv
```

### 1. Start Localnet (Instant)

```bash
# Terminal 1: Start Anvil
anvil --port 8545 --chain-id 77776

# Terminal 2: In another terminal
cd /root/agentpay
```

### 2. Deploy Contracts

```bash
# Set environment
export TEMPO_PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80

# Deploy to localnet
forge script script/DeployAgentPay.s.sol \
  --rpc-url http://localhost:8545 \
  --broadcast \
  -vvvv
```

**Output:**
```
PaymentStream deployed at: 0x5FbDB2315678afecb367f032d93F642f64180aa3
AgentRegistry deployed at: 0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512
```

### 3. Run Fullstack Demo (Complete Stack)

```bash
# Start localnet + deploy contracts + launch dashboard (3-in-1!)
./fullstack_demo.sh
```

**What it does:**
- ⚡ Starts Anvil localnet
- 🏗️  Deploys PaymentStream & AgentRegistry
- 🎨 Updates dashboard with contract addresses
- 🖥️  Launches React dashboard at http://localhost:3001

**Dashboard Features:**
- Connect wallet (MetaMask)
- View active payment streams
- Monitor budget usage with BudgetGuard
- Create/start/claim streams in real-time

### 4. Run Demo (Contracts Only)

```bash
# Full streaming payment lifecycle (contracts only)
./demo_stream.sh
```

**What it does:**
- Creates payment stream (1 ETH/sec, 10 ETH total)
- Starts streaming
- Waits 3 seconds (accumulates ~3 ETH)
- Claims payments
- Verifies balance

### 5. Test Python SDK

```bash
# Run full SDK demo with budget guard integration
python3 sdk_demo.py
```

**SDK Features:**
- `TempoNetwork` - Auto-configuration for localnet/moderato/mainnet
- `PaymentStream` - Create, start, pause, claim streams
- `BudgetGuard` - Session limits, per-request caps, spending analytics

**Manual SDK Usage:**
```python
from sdk.tempo_network import TempoNetwork
from sdk.payment_stream import PaymentStream
from sdk.budget_guard import BudgetGuard

# Connect
network = TempoNetwork('localnet')

# Create stream
stream = PaymentStream(network)
tx = stream.create_stream(
    recipient="0x...",
    rate_per_second=1.0,
    total_amount=10.0
)

# Budget control
guard = BudgetGuard(network)
guard.set_session_limit("agent_001", daily_limit=100.0)
if guard.can_transfer("agent_001", 5.0):
    print("✓ Payment allowed")
```

### 6. Start Dashboard Manually

```bash
# Start dashboard with deployed contracts
cd dashboard
pnpm dev  # http://localhost:3001
```

---

## 📊 Contract Addresses

### Localnet (Anvil)
```
Network:      Tempo Localnet (Chain ID: 77776)
RPC:          http://localhost:8545
Explorer:     http://localhost:4000

PaymentStream:  0x5FbDB2315678afecb367f032d93F642f64180aa3
AgentRegistry:  0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512

Deployer:       0x1804c8AB1F12E6bbf3894d4083f33e07309d1f38
```

### Tempo Moderato (Testnet) - Pending
```
Network:      Tempo Moderato (Chain ID: 42431)
RPC:          https://rpc.moderato.tempo.xyz
Explorer:     https://explore.testnet.tempo.xyz
Faucet:       https://explore.testnet.tempo.xyz/faucet

Get testnet USD before deploying!
```

---

## 🧪 Testing

```bash
# Run all tests
forge test -vvv

# Test specific contract
forge test --match-contract PaymentStream -vvv

# Gas report
forge test --gas-report
```

---

## 🛠️ Development

### Project Structure

```
/root/agentpay/
├── contracts/           # Solidity source
│   ├── PaymentStream.sol
│   └── AgentRegistry.sol
├── script/              # Forge deployment scripts
│   └── DeployAgentPay.s.sol
├── test/                # Contract tests
├── sdk/                 # Python SDK
│   ├── tempo_network.py
│   ├── payment_stream.py
│   └── budget_guard.py
├── dashboard/           # React/Next.js frontend
│   ├── src/
│   └── pages/
├── demo_stream.sh       # Live demo script
└── deployments/         # Deployment artifacts
    └── agentpay_localnet.json
```

### Add New Features

1. **Create contract** in `contracts/`
2. **Write deployment script** in `script/`
3. **Add tests** in `test/`
4. **Update SDK** in `sdk/`
5. **Commit & push** to GitHub

---

## 🌐 Deploy to Tempo Moderato

### Step 1: Get Testnet USD

```bash
# Visit faucet
open https://explore.testnet.tempo.xyz/faucet

# Add USD to your wallet (Anvil default key #0)
Address: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
```

### Step 2: Update `.env`

```bash
TEMPO_NETWORK=moderato
TEMPO_RPC=https://rpc.moderato.tempo.xyz
TEMPO_PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
DEPLOYMENT_NETWORK=moderato
```

### Step 3: Deploy

```bash
forge script script/DeployAgentPay.s.sol \
  --rpc-url https://rpc.moderato.tempo.xyz \
  --broadcast \
  -vvvv
```

### Step 4: Verify

```bash
# Get addresses from output
forge verify-contract \
  --chain-id 42431 \
  0xYOUR_ADDRESS \
  src/PaymentStream.sol:PaymentStream
```

---

## 💡 Use Cases

### 1. AI Agent API Payments
```python
# Pay per second of computation
stream = sdk.create_stream(
    agent_address="0x...",
    rate=0.001,  # 0.001 USD/sec
    total=10.0   # $10 allocated
)
stream.start()
# ... run agent ...
stream.claim()
```

### 2. Budget Guard for Enterprises
```python
# Limit spending per session
guard = sdk.deploy_budget_guard(
    session_id="user-123",
    daily_limit=100.0,  # $100 max/day
    per_request_limit=10.0  # $10 max/request
)
```

### 3. Revenue Splitting
```python
# 20% to treasury, 80% to creator
distributor = sdk.deploy_fee_distributor(
    agent_address="0x...",
    splits=[
        {"address": "0xTREASURY", "percentage": 20},
        {"address": "0xCREATOR", "percentage": 80}
    ]
)
```

---

## 📚 Documentation

- [Tempo MPP Spec](https://docs.tempo.xyz/mpp)
- [TIP-20 Token Standard](https://github.com/tempo-xyz/TIPs/blob/main/TIPs/tip-20.md)
- [Foundry Book](https://book.getfoundry.sh/)
- [Web3.py Docs](https://web3py.readthedocs.io/)

---

## 🔒 Security

- **Audits**: Pending (community welcome!)
- **Bug Bounty**: Contact `security@eidolon-agent.github.io`
- **Best Practices**:
  - Reentrancy guards in payment flows
  - Rate limiting on claim()
  - Access control on registry
  - Emergency pause mechanism (future)

---

## 🤝 Contributing

1. Fork the repo
2. Create feature branch
3. Write tests
4. Submit PR
5. Deploy to testnet
6. Demo working contract

**Current Status**: 🚧 MVP - Ready for community testing!

---

## 📞 Support

- **Discussions**: [GitHub Issues](https://github.com/eidolon-agent/agentpay-tempo/issues)
- **Demo**: Run `./demo_stream.sh`
- **SDK**: `pip install /root/agentpay/sdk`
- **Docs**: Check `docs/` folder

---

## 🎓 Learning Resources

- **Tempo Whitepaper**: https://tempo.xyz/whitepaper.pdf
- **Streaming Payments**: [Raft Protocol Blog](https://raft.money/blog)
- **Foundry Tutorial**: [Forge Masterclass](https://www.youtube.com/watch?v=7R3294)
- **AI Agent Economy**: [Agentverse Docs](https://docs.agentverse.ai)

---

## 📝 License

MIT License - feel free to use in commercial projects!

---

**Built with ❤️ for the AI Agent Economy**  
*AgentPay - Powered by Tempo MPP*
