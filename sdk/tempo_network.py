"""
Tempo Network Configuration & RPC Management

Supports Mainnet, Moderato (testnet), and Localnet
Auto-detects network parameters from chain ID
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
from dataclasses import dataclass

# Official Tempo Network Configuration
TEMPO_NETWORKS: Dict[str, Dict[str, Any]] = {
    "mainnet": {
        "chain_id": 4217,
        "rpc": "https://rpc.tempo.xyz",
        "ws_rpc": "wss://rpc.tempo.xyz",
        "explorer": "https://explore.tempo.xyz",
        "currency": "USD",
        "decimals": 18,
        "gas_token": "usd",
        "avg_block_time": 0.6
    },
    "moderato": {  # Official Testnet
        "chain_id": 42431,
        "rpc": "https://rpc.moderato.tempo.xyz",
        "ws_rpc": "wss://rpc.moderato.tempo.xyz",
        "explorer": "https://explore.testnet.tempo.xyz",
        "currency": "USD",
        "decimals": 18,
        "gas_token": "usd",
        "avg_block_time": 0.6,
        "faucet": "https://explore.testnet.tempo.xyz/faucet"
    },
    "localnet": {  # Local Development
        "chain_id": 77776,
        "rpc": "http://localhost:8545",
        "ws_rpc": "ws://localhost:8545",
        "explorer": "http://localhost:4000",
        "currency": "USD",
        "decimals": 18,
        "gas_token": "usd",
        "avg_block_time": 0.6
    }
}


@dataclass
class NetworkConfig:
    """Network configuration with validation"""
    name: str
    chain_id: int
    rpc: str
    explorer: str
    currency: str
    decimals: int
    faucet: Optional[str] = None
    
    @classmethod
    def from_name(cls, network_name: str) -> "NetworkConfig":
        """Create NetworkConfig from network name"""
        if network_name not in TEMPO_NETWORKS:
            raise ValueError(f"Unknown network: {network_name}. Available: {list(TEMPO_NETWORKS.keys())}")
        
        config = TEMPO_NETWORKS[network_name]
        return cls(
            name=network_name,
            chain_id=config["chain_id"],
            rpc=config["rpc"],
            explorer=config["explorer"],
            currency=config["currency"],
            decimals=config["decimals"],
            faucet=config.get("faucet")
        )
    
    @classmethod
    def from_chain_id(cls, chain_id: int) -> Optional["NetworkConfig"]:
        """Create NetworkConfig from chain ID"""
        for name, config in TEMPO_NETWORKS.items():
            if config["chain_id"] == chain_id:
                return cls.from_name(name)
        return None


class TempoNetwork:
    """
    Tempo Network manager with auto-configuration
    
    Usage:
        network = TempoNetwork("moderato")
        print(network.rpc)  # https://rpc.moderato.tempo.xyz
        print(network.get_explorer_tx("0x..."))  # Explorer URL for transaction
    """
    
    def __init__(self, network_name: str = None, custom_config: Dict = None):
        """
        Initialize Tempo network connection
        
        Args:
            network_name: One of "mainnet", "moderato", "localnet"
            custom_config: Override with custom RPC/explorer (for testing)
        """
        # Use environment variable or parameter
        if network_name is None:
            network_name = os.getenv("DEPLOYMENT_NETWORK", "moderato")
        
        self._config = NetworkConfig.from_name(network_name)
        
        # Apply custom overrides
        if custom_config:
            for key, value in custom_config.items():
                if hasattr(self._config, key):
                    object.__setattr__(self._config, key, value)
        
        self._name = self._config.name
        self._chain_id = self._config.chain_id
        self._rpc = self._config.rpc
        self._explorer = self._config.explorer
        self._currency = self._config.currency
        self._decimals = self._config.decimals
        self._faucet = self._config.faucet
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def chain_id(self) -> int:
        return self._chain_id
    
    @property
    def rpc(self) -> str:
        return self._rpc
    
    @property
    def explorer(self) -> str:
        return self._explorer
    
    @property
    def currency(self) -> str:
        return self._currency
    
    @property
    def decimals(self) -> int:
        return self._decimals
    
    @property
    def faucet(self) -> Optional[str]:
        return self._faucet
    
    def get_explorer_tx(self, tx_hash: str) -> str:
        """Get transaction explorer URL"""
        return f"{self._explorer}/tx/{tx_hash}"
    
    def get_explorer_address(self, address: str) -> str:
        """Get address explorer URL"""
        return f"{self._explorer}/address/{address}"
    
    def format_amount(self, amount_usd: float) -> str:
        """Format amount in currency"""
        return f"${amount_usd:.2f} {self._currency}"
    
    def to_wei(self, amount_usd: float) -> int:
        """Convert USD amount to smallest unit (18 decimals)"""
        return int(amount_usd * (10 ** self._decimals))
    
    def from_wei(self, wei_amount: int) -> float:
        """Convert from smallest unit to USD"""
        return wei_amount / (10 ** self._decimals)
    
    def __repr__(self) -> str:
        return f"TempoNetwork(name={self._name}, chain_id={self._chain_id}, rpc={self._rpc})"


def get_network_config(network_name: str = None) -> NetworkConfig:
    """Helper to get raw network config"""
    if network_name is None:
        network_name = os.getenv("DEPLOYMENT_NETWORK", "moderato")
    return NetworkConfig.from_name(network_name)
