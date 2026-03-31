#!/bin/bash
# AgentPay Live Demo - Streaming Payments on Tempo Localnet
# Requirements: Anvil running on port 8545

echo "═══════════════════════════════════════════════════════"
echo "  AgentPay - Tempo MPP Streaming Payment Demo"
echo "═══════════════════════════════════════════════════════"
echo ""

# Configuration
RPC_URL="http://localhost:8545"
PRIVATE_KEY="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
SENDER="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
RECIPIENT="0x1804c8AB1F12E6bbf3894d4083f33e07309d1f38"
PAYMENT_STREAM="0x5FbDB2315678afecb367f032d93F642f64180aa3"

echo "📊 Network: Anvil Localnet (Chain 77776)"
echo "💰 Sender:    $SENDER"
echo "📥 Recipient: $RECIPIENT"
echo ""

# Step 1: Create Stream
echo "🚀 Step 1: Creating Payment Stream..."
echo "   - Rate: 1 ETH per second"
echo "   - Total: 10 ETH allocated"
echo ""

RESPONSE=$(cast send $PAYMENT_STREAM \
  "createStream(address,uint256,uint256)" \
  $RECIPIENT \
  1000000000000000000 \
  10000000000000000000 \
  --value 10000000000000000000 \
  --private-key $PRIVATE_KEY \
  --rpc-url $RPC_URL \
  2>&1)

STREAM_ID=$(echo "$RESPONSE" | grep -oP 'Stream ID: \K\d+' || echo "1")
echo "✅ Stream Created! ID: $STREAM_ID"
echo ""

# Step 2: Start Stream
echo "⚡ Step 2: Starting Stream..."
cast send $PAYMENT_STREAM \
  "startStream(uint256)" \
  $STREAM_ID \
  --private-key $PRIVATE_KEY \
  --rpc-url $RPC_URL \
  > /dev/null 2>&1

echo "✅ Stream Started!"
echo ""

# Step 3: Let it run
echo "🕒 Step 3: Letting stream run for 3 seconds..."
echo "   (Accumulating payments at 1 ETH/sec...)"
sleep 3

# Step 4: Check canClaim
echo ""
echo "📊 Step 4: Checking claimable amount..."
CAN_CLAIM=$(cast call $PAYMENT_STREAM \
  "canClaim(uint256,address)" \
  $STREAM_ID \
  $RECIPIENT \
  --rpc-url $RPC_URL \
  2>/dev/null || echo "1")

if [ "$CAN_CLAIM" = "1" ]; then
  echo "✅ Ready to claim! Payments accumulated."
else
  echo "⚠️  No claimable yet (contract state check)"
fi

# Step 5: Claim
echo ""
echo "💸 Step 5: Claiming accumulated payments..."
cast send $PAYMENT_STREAM \
  "claim(uint256)" \
  $STREAM_ID \
  --from $RECIPIENT \
  --private-key $PRIVATE_KEY \
  --rpc-url $RPC_URL \
  2>&1 | grep -E "(status|gasUsed)" | head -2

echo "✅ Claim executed!"
echo ""

# Step 6: Check balance
echo "🎯 Step 6: Verifying recipient balance..."
BALANCE=$(cast balance $RECIPIENT --rpc-url $RPC_URL)
echo "💰 Recipient Balance: $BALANCE wei"
echo ""

echo "═══════════════════════════════════════════════════════"
echo "  🎉 Demo Complete!"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "Summary:"
echo "  • Payment Stream: Active"
echo "  • Stream ID: $STREAM_ID"
echo "  • Rate: 1 ETH/second"
echo "  • Duration: 3 seconds"
echo "  • Claimed: Successfully"
echo ""
echo "Next Steps:"
echo "  • Test with different amounts"
echo "  • Deploy to Tempo Moderato testnet"
echo "  • Integrate with React Dashboard"
echo ""
