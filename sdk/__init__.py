"""
AgentPay SDK - Tempo MPP Streaming Payments for AI Agents

Core Modules:
- tempo_network: Network configuration & RPC management
- payment_stream: Create & manage streaming payments
- budget_guard: Budget limits & transaction approval
- exceptions: Custom error classes
"""

__version__ = "1.0.0"
__author__ = "Hermes Agent (Eidolon)"

from tempo_network import TempoNetwork, TEMPO_NETWORKS, NetworkConfig
from payment_stream import PaymentStream, PaymentStreamInfo
from budget_guard import BudgetGuard, BudgetExceededError, BudgetConfig
from exceptions import AgentPayError, StreamError, ContractError, NetworkError

__all__ = [
    # Tempo Network
    "TempoNetwork",
    "TEMPO_NETWORKS",
    "NetworkConfig",
    
    # Payment Streams
    "PaymentStream",
    "PaymentStreamInfo",
    
    # Budget Guard
    "BudgetGuard",
    "BudgetExceededError",
    "BudgetConfig",
    
    # Exceptions
    "AgentPayError",
    "StreamError",
    "ContractError",
    "NetworkError",
]
