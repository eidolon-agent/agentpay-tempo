"""
PaymentStream - Tempo MPP Streaming Payments

Manages real-time per-second payment streams on Tempo L1.
Supports create, start, stop, claim, and refund operations.
"""

import os
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict

from tempo_network import TempoNetwork, TEMPO_NETWORKS
from exceptions import StreamError, ContractError, NetworkError


@dataclass
class PaymentStreamInfo:
    """Information about a payment stream"""
    stream_id: str
    sender: str
    recipient: str
    total_amount: float
    rate_per_second: float
    claimed_amount: float
    remaining_amount: float
    start_time: Optional[float]
    end_time: Optional[float]
    status: str  # "active", "completed", "cancelled"
    
    def to_dict(self) -> Dict:
        return asdict(self)


class PaymentStream:
    """
    Manage streaming payments on Tempo MPP
    
    Usage:
        stream = PaymentStream(
            network="moderato",
            private_key=os.getenv("TEMPO_PRIVATE_KEY")
        )
        
        # Create stream
        stream_id = stream.create_stream(
            recipient="0x...",
            total_amount=100.0,  # USD
            rate_per_second=1.0   # USD/sec
        )
        
        # Start streaming
        stream.start_stream(stream_id)
        
        # Monitor
        info = stream.get_stream_info(stream_id)
        print(f"Claimed: ${info.claimed_amount:.2f}")
    """
    
    def __init__(
        self,
        network: str = None,
        private_key: str = None,
        rpc_url: str = None,
        contract_address: str = None
    ):
        """
        Initialize PaymentStream manager
        
        Args:
            network: Tempo network name ("mainnet", "moderato", "localnet")
            private_key: Wallet private key for signing transactions
            rpc_url: Override default RPC endpoint
            contract_address: Override deployed contract address
        """
        # Setup network
        self._network_name = network or os.getenv("DEPLOYMENT_NETWORK", "moderato")
        self._tempo = TempoNetwork(self._network_name)
        
        if rpc_url:
            # Create new instance with custom RPC
            self._tempo = TempoNetwork(
                self._network_name,
                custom_config={"rpc": rpc_url}
            )
        
        self._private_key = private_key or os.getenv("TEMPO_PRIVATE_KEY")
        self._contract_address = contract_address
        
        # Stream storage (in production, this would be on-chain)
        self._streams: Dict[str, PaymentStreamInfo] = {}
        
        # Initialize Web3 connection
        self._w3 = None
        self._connect()
    
    def _connect(self):
        """Connect to Tempo RPC"""
        try:
            from web3 import Web3
            self._w3 = Web3(Web3.HTTPProvider(self._tempo.rpc))
            
            if not self._w3.is_connected():
                raise NetworkError(f"Failed to connect to {self._tempo.rpc}")
            
            # Verify chain ID
            chain_id = self._w3.eth.chain_id
            if chain_id != self._tempo.chain_id:
                raise NetworkError(
                    f"Chain ID mismatch: expected {self._tempo.chain_id}, got {chain_id}"
                )
        
        except ImportError:
            raise NetworkError("web3 library not installed: pip install web3")
        except Exception as e:
            raise NetworkError(f"Connection failed: {e}")
    
    def _get_account(self):
        """Get wallet account from private key"""
        if not self._private_key:
            raise StreamError("No private key configured")
        
        from eth_account import Account
        try:
            return Account.from_key(self._private_key)
        except Exception as e:
            raise StreamError(f"Invalid private key: {e}")
    
    def create_stream(
        self,
        recipient: str,
        total_amount: float,
        rate_per_second: float,
        sender: str = None
    ) -> str:
        """
        Create a new payment stream
        
        Args:
            recipient: Wallet address receiving payments
            total_amount: Total USD amount to stream
            rate_per_second: USD per second streaming rate
            sender: Override sender address (default: private_key wallet)
        
        Returns:
            stream_id: Unique identifier for the stream
        
        Raises:
            StreamError: If recipient address is invalid or amount is negative
        """
        # Validate inputs
        if not recipient.startswith("0x") or len(recipient) != 42:
            raise StreamError(f"Invalid recipient address: {recipient}")
        
        if total_amount <= 0:
            raise StreamError("Total amount must be positive")
        
        if rate_per_second <= 0:
            raise StreamError("Rate must be positive")
        
        # Get sender
        if sender is None:
            account = self._get_account()
            sender = account.address
        
        # Generate stream ID
        stream_id = f"stream_{int(time.time())}_{os.urandom(4).hex()}"
        
        # Calculate duration
        duration_seconds = total_amount / rate_per_second
        
        # Create stream info (in production, this would deploy on-chain)
        stream_info = PaymentStreamInfo(
            stream_id=stream_id,
            sender=sender,
            recipient=recipient,
            total_amount=total_amount,
            rate_per_second=rate_per_second,
            claimed_amount=0.0,
            remaining_amount=total_amount,
            start_time=None,
            end_time=time.time() + duration_seconds,
            status="created"
        )
        
        # Store locally (for demo/testing)
        self._streams[stream_id] = stream_info
        
        # TODO: Actually deploy to contract
        # self._deploy_to_contract(stream_info)
        
        return stream_id
    
    def start_stream(self, stream_id: str) -> bool:
        """
        Start streaming payments for a created stream
        
        Args:
            stream_id: ID from create_stream()
        
        Returns:
            True if stream started successfully
        
        Raises:
            StreamError: If stream doesn't exist or already started
        """
        if stream_id not in self._streams:
            raise StreamError(f"Stream not found: {stream_id}")
        
        stream = self._streams[stream_id]
        
        if stream.status != "created":
            raise StreamError(f"Stream is not in 'created' status: {stream.status}")
        
        # Update status
        stream.start_time = time.time()
        stream.status = "active"
        
        # TODO: Call contract startStream()
        # self._call_contract("startStream", stream_id)
        
        return True
    
    def stop_stream(self, stream_id: str) -> bool:
        """
        Stop streaming payments
        
        Args:
            stream_id: Stream to stop
        
        Returns:
            True if stream stopped
        """
        if stream_id not in self._streams:
            raise StreamError(f"Stream not found: {stream_id}")
        
        stream = self._streams[stream_id]
        
        if stream.status != "active":
            raise StreamError(f"Stream is not active: {stream.status}")
        
        stream.status = "cancelled"
        
        # TODO: Call contract stopStream()
        
        return True
    
    def claim(self, stream_id: str) -> float:
        """
        Claim accumulated payment for recipient
        
        Args:
            stream_id: Stream to claim from
        
        Returns:
            Amount claimed in USD
        
        Raises:
            StreamError: If not recipient or stream not active
        """
        if stream_id not in self._streams:
            raise StreamError(f"Stream not found: {stream_id}")
        
        stream = self._streams[stream_id]
        
        if stream.status != "active":
            raise StreamError(f"Stream is not active: {stream.status}")
        
        # Get current account (must be recipient)
        account = self._get_account()
        if account.address != stream.recipient:
            raise StreamError("Only recipient can claim payments")
        
        # Calculate claimable amount
        if stream.start_time is None:
            claimable = 0.0
        else:
            elapsed = time.time() - stream.start_time
            claimable = min(elapsed * stream.rate_per_second, stream.remaining_amount)
        
        # Update stream info
        stream.claimed_amount += claimable
        stream.remaining_amount -= claimable
        
        if stream.remaining_amount <= 0:
            stream.status = "completed"
        
        # TODO: Actually transfer on-chain
        # self._call_contract("claim", stream_id, claimable)
        
        return claimable
    
    def refund(self, stream_id: str) -> float:
        """
        Claim remaining balance for sender (stop stream)
        
        Args:
            stream_id: Stream to refund
        
        Returns:
            Amount refunded in USD
        """
        if stream_id not in self._streams:
            raise StreamError(f"Stream not found: {stream_id}")
        
        stream = self._streams[stream_id]
        
        # Get current account (must be sender)
        account = self._get_account()
        if account.address != stream.sender:
            raise StreamError("Only sender can request refund")
        
        refund_amount = stream.remaining_amount
        
        # Stop stream
        self.stop_stream(stream_id)
        
        # Update to completed if fully refunded
        if refund_amount >= stream.total_amount:
            stream.status = "completed"
        
        # TODO: Transfer on-chain
        # self._call_contract("refund", stream_id, refund_amount)
        
        return refund_amount
    
    def get_stream_info(self, stream_id: str) -> PaymentStreamInfo:
        """Get current stream information"""
        if stream_id not in self._streams:
            raise StreamError(f"Stream not found: {stream_id}")
        
        stream = self._streams[stream_id]
        
        # Update calculated fields for active streams
        if stream.status == "active" and stream.start_time:
            elapsed = time.time() - stream.start_time
            elapsed_claimed = elapsed * stream.rate_per_second
            max_claimable = stream.total_amount - stream.claimed_amount
            stream.claimed_amount += min(elapsed_claimed, max_claimable)
            stream.remaining_amount = stream.total_amount - stream.claimed_amount
        
        return stream
    
    def list_streams(self, sender: str = None, recipient: str = None) -> List[PaymentStreamInfo]:
        """List all streams with optional filters"""
        result = []
        
        for stream in self._streams.values():
            if sender and stream.sender != sender:
                continue
            if recipient and stream.recipient != recipient:
                continue
            result.append(stream)
        
        return result
    
    def get_claimable_amount(self, stream_id: str) -> float:
        """Get amount that can be claimed by recipient"""
        stream = self.get_stream_info(stream_id)
        
        if stream.status != "active" or stream.start_time is None:
            return 0.0
        
        elapsed = time.time() - stream.start_time
        expected_claimed = elapsed * stream.rate_per_second
        current_claimed = stream.claimed_amount
        
        return max(0, min(expected_claimed - current_claimed, stream.remaining_amount))
    
    def format_amount(self, amount_usd: float) -> str:
        """Format amount with currency"""
        return self._tempo.format_amount(amount_usd)
    
    def get_explorer_url(self, stream_id: str) -> str:
        """Get explorer URL for stream"""
        return self._tempo.get_explorer_tx(stream_id)
