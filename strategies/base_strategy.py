"""
Base Strategy Class - All trading strategies inherit from this
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import pandas as pd

class BaseStrategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, name: str, params: Dict = None):
        self.name = name
        self.params = params or {}
        self.signals = []
        
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals from market data
        Returns DataFrame with 'signal' column: 1 for BUY, -1 for SELL, 0 for HOLD
        """
        pass
    
    @abstractmethod
    def should_enter(self, data: pd.DataFrame) -> Optional[str]:
        """
        Check if we should enter a trade
        Returns: 'BUY', 'SELL', or None
        """
        pass
    
    @abstractmethod
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """
        Check if we should exit a position
        Returns: True to exit, False to hold
        """
        pass
    
    def calculate_stop_loss(self, entry_price: float, order_type: str, 
                          stop_loss_pips: float = 50) -> float:
        """Calculate stop loss price"""
        if order_type == 'BUY':
            return entry_price - (stop_loss_pips * 0.0001)
        else:
            return entry_price + (stop_loss_pips * 0.0001)
    
    def calculate_take_profit(self, entry_price: float, order_type: str,
                             take_profit_pips: float = 100) -> float:
        """Calculate take profit price"""
        if order_type == 'BUY':
            return entry_price + (take_profit_pips * 0.0001)
        else:
            return entry_price - (take_profit_pips * 0.0001)
    
    def get_params(self) -> Dict:
        """Get strategy parameters"""
        return self.params
    
    def set_params(self, params: Dict):
        """Update strategy parameters"""
        self.params.update(params)

