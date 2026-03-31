"""
AgentPay SDK - Custom Exceptions

Hierarchical exception structure:
- AgentPayError (base)
  - StreamError
  - ContractError
  - NetworkError
  - BudgetExceededError (in budget_guard.py)
"""


class AgentPayError(Exception):
    """Base exception for AgentPay SDK errors"""
    
    def __init__(self, message: str, code: str = None):
        super().__init__(message)
        self.message = message
        self.code = code or "AGENTPAY_ERROR"
    
    def __str__(self):
        return f"[{self.code}] {self.message}"


class StreamError(AgentPayError):
    """Payment stream operation errors"""
    
    def __init__(self, message: str):
        super().__init__(message, code="STREAM_ERROR")


class ContractError(AgentPayError):
    """Smart contract interaction errors"""
    
    def __init__(self, message: str, tx_hash: str = None):
        super().__init__(message, code="CONTRACT_ERROR")
        self.tx_hash = tx_hash


class NetworkError(AgentPayError):
    """Tempo network connection errors"""
    
    def __init__(self, message: str, rpc_url: str = None):
        super().__init__(message, code="NETWORK_ERROR")
        self.rpc_url = rpc_url
