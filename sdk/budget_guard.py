"""
BudgetGuard - Spend Limits & Transaction Approval for AI Agents

Provides budget tracking, spend limits, and pre-transaction validation.
Profile-aware storage (respects HERMES_HOME environment variable).
"""

import os
import sys
import json
import sqlite3
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta


def get_hermes_home() -> Path:
    """Get Hermes home directory, respecting HERMES_HOME env var"""
    if "HERMES_HOME" in os.environ:
        return Path(os.environ["HERMES_HOME"])
    # Fallback to default
    return Path.home() / ".hermes"


def display_hermes_home() -> str:
    """Get display path for user messages"""
    home = get_hermes_home()
    if "HERMES_HOME" in os.environ:
        return str(home)
    return "~/.hermes"


@dataclass
class BudgetConfig:
    """Budget configuration for a wallet"""
    wallet_address: str
    daily_limit: float = 100.0
    monthly_limit: float = 1000.0
    single_tx_limit: float = 50.0
    currency: str = "USD"
    created_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = datetime.now().isoformat()


@dataclass
class TransactionRecord:
    """Record of a completed transaction"""
    id: int
    wallet_address: str
    amount: float
    currency: str
    timestamp: str
    tx_hash: Optional[str] = None
    description: Optional[str] = None


class BudgetGuard:
    """
    Manage spend budgets for AI agent payments
    
    Usage:
        guard = BudgetGuard(wallet_address="0xYourAgent")
        
        # Set limits
        guard.set_single_tx_limit(50.0)  # $50 per transaction
        guard.set_monthly_limit(500.0)   # $500 per month
        
        # Check before payment
        if guard.check_transaction_allowed(15.0):
            # Proceed with payment stream
            stream.create_stream(...)
        else:
            print("Budget exceeded!")
    
    Storage:
        Profile-aware SQLite database at {HERMES_HOME}/budget.db
        Each wallet address gets independent budget tracking
    """
    
    # Profile-aware database path
    _DB_PATH = None
    
    @classmethod
    def _get_db_path(cls) -> Path:
        """Get database path, lazy initialize"""
        if cls._DB_PATH is None:
            cls._DB_PATH = get_hermes_home() / "budget.db"
        return cls._DB_PATH
    
    @classmethod
    def reset_db_path(cls, path: str = None):
        """Reset database path (for testing)"""
        cls._DB_PATH = Path(path) if path else None
    
    def __init__(self, wallet_address: str = None):
        """
        Initialize BudgetGuard
        
        Args:
            wallet_address: Agent wallet to manage budget for
        """
        self._wallet_address = wallet_address
        self._config: Optional[BudgetConfig] = None
        
        # Ensure database exists
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database"""
        db_path = self._get_db_path()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Create configs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budget_configs (
                wallet_address TEXT PRIMARY KEY,
                daily_limit REAL DEFAULT 100.0,
                monthly_limit REAL DEFAULT 1000.0,
                single_tx_limit REAL DEFAULT 50.0,
                currency TEXT DEFAULT 'USD',
                created_at TEXT,
                updated_at TEXT
            )
        """)
        
        # Create transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wallet_address TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                tx_hash TEXT,
                description TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _get_config(self) -> BudgetConfig:
        """Get or create budget config for wallet"""
        if self._config:
            return self._config
        
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM budget_configs WHERE wallet_address = ?",
            (self._wallet_address,)
        )
        row = cursor.fetchone()
        
        if row:
            self._config = BudgetConfig(
                wallet_address=row[0],
                daily_limit=row[1],
                monthly_limit=row[2],
                single_tx_limit=row[3],
                currency=row[4],
                created_at=row[5],
                updated_at=row[6]
            )
        else:
            # Create default config
            self._config = BudgetConfig(
                wallet_address=self._wallet_address,
                daily_limit=100.0,
                monthly_limit=1000.0,
                single_tx_limit=50.0,
                currency="USD"
            )
            self._save_config()
        
        conn.close()
        return self._config
    
    def _save_config(self):
        """Save budget config to database"""
        if not self._config:
            return
        
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        self._config.updated_at = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT OR REPLACE INTO budget_configs 
            (wallet_address, daily_limit, monthly_limit, single_tx_limit, currency, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            self._config.wallet_address,
            self._config.daily_limit,
            self._config.monthly_limit,
            self._config.single_tx_limit,
            self._config.currency,
            self._config.created_at,
            self._config.updated_at
        ))
        
        conn.commit()
        conn.close()
    
    # ========== SETTERS ==========
    
    def set_daily_limit(self, amount: float) -> bool:
        """Set daily spending limit"""
        if amount <= 0:
            raise ValueError("Daily limit must be positive")
        
        config = self._get_config()
        config.daily_limit = amount
        self._save_config()
        return True
    
    def set_monthly_limit(self, amount: float) -> bool:
        """Set monthly spending limit"""
        if amount <= 0:
            raise ValueError("Monthly limit must be positive")
        
        config = self._get_config()
        config.monthly_limit = amount
        self._save_config()
        return True
    
    def set_single_tx_limit(self, amount: float) -> bool:
        """Set single transaction limit"""
        if amount <= 0:
            raise ValueError("Single TX limit must be positive")
        
        config = self._get_config()
        config.single_tx_limit = amount
        self._save_config()
        return True
    
    def set_currency(self, currency: str) -> bool:
        """Set currency (default: USD)"""
        config = self._get_config()
        config.currency = currency
        self._save_config()
        return True
    
    # ========== READERS ==========
    
    def get_budget_config(self) -> BudgetConfig:
        """Get full budget configuration"""
        return self._get_config()
    
    def get_daily_spent(self, date: datetime = None) -> float:
        """Get amount spent today"""
        if date is None:
            date = datetime.now()
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) FROM transactions
            WHERE wallet_address = ?
            AND timestamp BETWEEN ? AND ?
        """, (
            self._wallet_address,
            start_date.isoformat(),
            end_date.isoformat()
        ))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result
    
    def get_monthly_spent(self, month: int = None, year: int = None) -> float:
        """Get amount spent this month"""
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(seconds=1)
        
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) FROM transactions
            WHERE wallet_address = ?
            AND timestamp BETWEEN ? AND ?
        """, (
            self._wallet_address,
            start_date.isoformat(),
            end_date.isoformat()
        ))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result
    
    def get_remaining_daily(self) -> float:
        """Get remaining daily budget"""
        config = self._get_config()
        return max(0, config.daily_limit - self.get_daily_spent())
    
    def get_remaining_monthly(self) -> float:
        """Get remaining monthly budget"""
        config = self._get_config()
        return max(0, config.monthly_limit - self.get_monthly_spent())
    
    def get_budget_status(self) -> Dict[str, Any]:
        """Get comprehensive budget status"""
        config = self._get_config()
        
        return {
            "wallet_address": self._wallet_address,
            "currency": config.currency,
            "limits": {
                "daily": config.daily_limit,
                "monthly": config.monthly_limit,
                "single_tx": config.single_tx_limit
            },
            "spent": {
                "today": self.get_daily_spent(),
                "this_month": self.get_monthly_spent()
            },
            "remaining": {
                "daily": self.get_remaining_daily(),
                "monthly": self.get_remaining_monthly()
            },
            "usage_percent": {
                "daily": (self.get_daily_spent() / config.daily_limit) * 100 if config.daily_limit > 0 else 0,
                "monthly": (self.get_monthly_spent() / config.monthly_limit) * 100 if config.monthly_limit > 0 else 0
            }
        }
    
    # ========== VALIDATION ==========
    
    def check_transaction_allowed(self, amount: float, currency: str = "USD") -> bool:
        """
        Check if a transaction is allowed under current budget
        
        Args:
            amount: Transaction amount
            currency: Transaction currency (default: USD)
        
        Returns:
            True if transaction is within budget limits
        
        Raises:
            BudgetExceededError: If any limit is exceeded
        """
        config = self._get_config()
        
        # Check currency
        if currency != config.currency:
            # For demo, accept any USD-denominated currency
            if "USD" not in currency and "USD" not in config.currency:
                raise BudgetExceededError(
                    f"Currency mismatch: transaction uses {currency}, budget is {config.currency}"
                )
        
        # Check single TX limit
        if amount > config.single_tx_limit:
            raise BudgetExceededError(
                f"Transaction amount ${amount:.2f} exceeds single TX limit ${config.single_tx_limit:.2f}",
                limit_type="single_tx",
                suggested_max=config.single_tx_limit
            )
        
        # Check daily limit
        daily_remaining = self.get_remaining_daily()
        if amount > daily_remaining:
            raise BudgetExceededError(
                f"${amount:.2f} exceeds remaining daily budget of ${daily_remaining:.2f}",
                limit_type="daily",
                suggested_max=daily_remaining
            )
        
        # Check monthly limit
        monthly_remaining = self.get_remaining_monthly()
        if amount > monthly_remaining:
            raise BudgetExceededError(
                f"${amount:.2f} exceeds remaining monthly budget of ${monthly_remaining:.2f}",
                limit_type="monthly",
                suggested_max=monthly_remaining
            )
        
        return True
    
    def record_transaction(self, amount: float, tx_hash: str = None, description: str = None) -> bool:
        """
        Record a completed transaction
        
        Args:
            amount: Transaction amount in USD
            tx_hash: Blockchain transaction hash
            description: Optional description
        
        Returns:
            True if recorded successfully
        """
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO transactions (wallet_address, amount, currency, timestamp, tx_hash, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self._wallet_address,
            amount,
            self._get_config().currency,
            datetime.now().isoformat(),
            tx_hash,
            description
        ))
        
        conn.commit()
        conn.close()
        return True
    
    def get_transaction_history(self, limit: int = 100) -> List[TransactionRecord]:
        """Get recent transaction history"""
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, wallet_address, amount, currency, timestamp, tx_hash, description
            FROM transactions
            WHERE wallet_address = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (self._wallet_address, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            TransactionRecord(
                id=row[0],
                wallet_address=row[1],
                amount=row[2],
                currency=row[3],
                timestamp=row[4],
                tx_hash=row[5],
                description=row[6]
            )
            for row in rows
        ]
    
    # ========== UTILITY ==========
    
    def reset_budget(self, preserve_config: bool = True) -> bool:
        """Reset all spent amounts (for testing)"""
        db_path = self._get_db_path()
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        if preserve_config:
            # Keep config, delete transactions
            cursor.execute(
                "DELETE FROM transactions WHERE wallet_address = ?",
                (self._wallet_address,)
            )
        else:
            # Delete everything
            cursor.execute(
                "DELETE FROM budget_configs WHERE wallet_address = ?",
                (self._wallet_address,)
            )
            cursor.execute(
                "DELETE FROM transactions WHERE wallet_address = ?",
                (self._wallet_address,)
            )
            self._config = None
        
        conn.commit()
        conn.close()
        return True
    
    def format_currency(self, amount: float) -> str:
        """Format amount with currency"""
        config = self._get_config()
        return f"${amount:.2f} {config.currency}"


class BudgetExceededError(Exception):
    """Raised when budget limit is exceeded"""
    
    def __init__(self, message: str, limit_type: str = None, suggested_max: float = None):
        super().__init__(message)
        self.limit_type = limit_type
        self.suggested_max = suggested_max
    
    def __str__(self):
        base_msg = super().__str__()
        if self.limit_type:
            return f"[{self.limit_type.upper()}] {base_msg}"
        return base_msg
