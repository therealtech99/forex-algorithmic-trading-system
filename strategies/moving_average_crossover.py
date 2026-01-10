"""
Moving Average Crossover Strategy
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional
from .base_strategy import BaseStrategy
import ta

class MovingAverageCrossover(BaseStrategy):
    """
    Simple Moving Average Crossover Strategy
    Buy when fast MA crosses above slow MA
    Sell when fast MA crosses below slow MA
    """
    
    def __init__(self, params: Dict = None):
        default_params = {
            'fast_period': 10,
            'slow_period': 30,
            'stop_loss_pips': 50,
            'take_profit_pips': 100
        }
        if params:
            default_params.update(params)
        super().__init__('Moving Average Crossover', default_params)
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals"""
        df = data.copy()
        
        # Calculate moving averages
        fast_ma = ta.trend.SMAIndicator(df['close'], window=self.params['fast_period']).sma_indicator()
        slow_ma = ta.trend.SMAIndicator(df['close'], window=self.params['slow_period']).sma_indicator()
        
        # Generate signals
        df['fast_ma'] = fast_ma
        df['slow_ma'] = slow_ma
        df['signal'] = 0
        
        # Buy signal: fast MA crosses above slow MA
        df.loc[(fast_ma > slow_ma) & (fast_ma.shift(1) <= slow_ma.shift(1)), 'signal'] = 1
        
        # Sell signal: fast MA crosses below slow MA
        df.loc[(fast_ma < slow_ma) & (fast_ma.shift(1) >= slow_ma.shift(1)), 'signal'] = -1
        
        return df
    
    def should_enter(self, data: pd.DataFrame) -> Optional[str]:
        """Check entry conditions"""
        if len(data) < self.params['slow_period']:
            return None
        
        df = self.generate_signals(data)
        last_signal = df['signal'].iloc[-1]
        
        if last_signal == 1:
            return 'BUY'
        elif last_signal == -1:
            return 'SELL'
        
        return None
    
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """Check exit conditions"""
        if len(current_data) < self.params['slow_period']:
            return False
        
        df = self.generate_signals(current_data)
        last_signal = df['signal'].iloc[-1]
        
        # Exit if signal reverses
        if position['type'] == 'BUY' and last_signal == -1:
            return True
        elif position['type'] == 'SELL' and last_signal == 1:
            return True
        
        return False

