#!/bin/bash
# Fullstack AgentPay Demo - Localnet + Dashboard
# Runs everything in one command!

set -e

echo "═══════════════════════════════════════════════════════"
echo "  🚀 AgentPay Fullstack Demo"
echo "═══════════════════════════════════════════════════════"
echo ""

# Configuration
ANVIL_PORT=8545
DASHBOARD_PORT=3001
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Kill existing processes
echo "🔧 Step 1: Cleaning up existing processes..."
pkill -f "anvil" 2>/dev/null || true
pkill -f "next dev" 2>/dev/null || true
sleep 2

# Start Anvil (Localnet)
echo "⚡ Step 2: Starting Anvil Localnet (Port $ANVIL_PORT)..."
anvil --port $ANVIL_PORT --chain-id 77776 --host 0.0.0.0 > /tmp/anvil.log 2>&1 &
ANVIL_PID=$!
sleep 3

# Verify Anvil is running
if ! kill -0 $ANVIL_PID 2>/dev/null; then
    echo "❌ Failed to start Anvil"
    cat /tmp/anvil.log
    exit 1
fi
echo "✅ Anvil running (PID: $ANVIL_PID)"

# Set environment variables
export TEMPO_PRIVATE_KEY="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
export TEMPO_RPC="http://localhost:$ANVIL_PORT"
export TEMPO_CHAIN_ID=77776

echo ""
echo "🏗️  Step 3: Deploying Smart Contracts..."
cd $SCRIPT_DIR/src
forge create PaymentStream.sol:PaymentStream \
    --private-key $TEMPO_PRIVATE_KEY \
    --rpc-url $TEMPO_RPC \
    --constructor-args "" 0x0000000000000000000000000000000000000000 0 \
    --broadcast \
    -vvvv | tee /tmp/deploy_output.txt

# Extract contract address
PAYMENT_STREAM=$(grep -oP 'deployed at: \K0x[a-fA-F0-9]+' /tmp/deploy_output.txt | head -1)

if [ -z "$PAYMENT_STREAM" ]; then
    echo "❌ Failed to deploy PaymentStream"
    exit 1
fi

echo "✅ PaymentStream deployed at: $PAYMENT_STREAM"

# Deploy AgentRegistry
cd $SCRIPT_DIR/src
forge create AgentRegistry.sol:AgentRegistry \
    --private-key $TEMPO_PRIVATE_KEY \
    --rpc-url $TEMPO_RPC \
    --constructor-args $PAYMENT_STREAM 0.1 \
    --broadcast \
    -vvvv | tee /tmp/deploy_output.txt

REGISTRY=$(grep -oP 'deployed at: \K0x[a-fA-F0-9]+' /tmp/deploy_output.txt | head -1)
echo "✅ AgentRegistry deployed at: $REGISTRY"

# Update dashboard config
echo ""
echo "🎨 Step 4: Configuring Dashboard..."
cd $SCRIPT_DIR/dashboard

# Create .env.local
cat > .env.local << EOF
NEXT_PUBLIC_AGENT_PAY_CONTRACT=$PAYMENT_STREAM
NEXT_PUBLIC_REGISTRY_CONTRACT=$REGISTRY
NEXT_PUBLIC_RPC_URL=http://localhost:$ANVIL_PORT
NEXT_PUBLIC_CHAIN_ID=$TEMPO_CHAIN_ID
EOF

echo "✅ Dashboard config updated with contract addresses"

# Start Dashboard
echo ""
echo "🖥️  Step 5: Starting Dashboard (Port $DASHBOARD_PORT)..."
cd $SCRIPT_DIR/dashboard
nohup pnpm dev > /tmp/dashboard.log 2>&1 &
DASHBOARD_PID=$!
sleep 8

# Verify dashboard
if ! kill -0 $DASHBOARD_PID 2>/dev/null; then
    echo "⚠️  Dashboard might still be starting..."
    sleep 5
fi

echo "✅ Dashboard server started (PID: $DASHBOARD_PID)"
echo ""

# Summary
echo "═══════════════════════════════════════════════════════"
echo "  🎉 Fullstack Demo Running!"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "📊 Smart Contracts:"
echo "   • PaymentStream:  $PAYMENT_STREAM"
echo "   • AgentRegistry:  $REGISTRY"
echo ""
echo "🖥️  Dashboard:"
echo "   • URL: http://localhost:$DASHBOARD_PORT"
echo "   • Status: Running"
echo ""
echo "🔧 Localnet:"
echo "   • RPC: http://localhost:$ANVIL_PORT"
echo "   • Chain ID: $TEMPO_CHAIN_ID"
echo "   • Deployer: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
echo ""
echo "💡 Quick Actions:"
echo "   • View Dashboard:  open http://localhost:$DASHBOARD_PORT  (manual)"
echo "   • Test Stream:     $SCRIPT_DIR/demo_stream.sh"
echo "   • Check Logs:      tail -f /tmp/dashboard.log"
echo "   • Stop Demo:       pkill -f 'anvil' && pkill -f 'next dev'"
echo ""
echo "📱 Test Accounts (Anvil):"
echo "   0: 0xf39...2266 (Private key available)"
echo "   1: 0x709...79C8"
echo "   2: 0x864...5dC7"
echo "   (Run 'anvil' to see all 10 accounts)"
echo ""
echo "═══════════════════════════════════════════════════════"
echo ""
echo "Keep this terminal open! Press Ctrl+C to stop services."
echo ""

# Wait for user to stop
trap "echo 'Stopping services...'; pkill -f 'anvil'; pkill -f 'next dev'; exit 0" INT

# Monitor both processes
while kill -0 $ANVIL_PID 2>/dev/null && kill -0 $DASHBOARD_PID 2>/dev/null; do
    sleep 5
done

echo ""
echo "⚠️  One of the services stopped. Demo ended."
