"""
RSI (Relative Strength Index) Strategy
"""
import pandas as pd
from typing import Dict, Optional
from .base_strategy import BaseStrategy
import ta

class RSIStrategy(BaseStrategy):
    """
    RSI-based trading strategy
    Buy when RSI < oversold level and exits oversold
    Sell when RSI > overbought level and exits overbought
    """
    
    def __init__(self, params: Dict = None):
        default_params = {
            'rsi_period': 14,
            'oversold': 30,
            'overbought': 70,
            'stop_loss_pips': 50,
            'take_profit_pips': 100
        }
        if params:
            default_params.update(params)
        super().__init__('RSI Strategy', default_params)
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals based on RSI"""
        df = data.copy()
        
        # Calculate RSI
        rsi = ta.momentum.RSIIndicator(df['close'], window=self.params['rsi_period']).rsi()
        df['rsi'] = rsi
        
        # Generate signals
        df['signal'] = 0
        
        # Buy signal: RSI crosses above oversold level
        df.loc[(rsi > self.params['oversold']) & (rsi.shift(1) <= self.params['oversold']), 'signal'] = 1
        
        # Sell signal: RSI crosses below overbought level
        df.loc[(rsi < self.params['overbought']) & (rsi.shift(1) >= self.params['overbought']), 'signal'] = -1
        
        return df
    
    def should_enter(self, data: pd.DataFrame) -> Optional[str]:
        """Check entry conditions"""
        if len(data) < self.params['rsi_period'] + 1:
            return None
        
        df = self.generate_signals(data)
        last_rsi = df['rsi'].iloc[-1]
        prev_rsi = df['rsi'].iloc[-2]
        
        # Buy when RSI exits oversold zone
        if prev_rsi <= self.params['oversold'] and last_rsi > self.params['oversold']:
            return 'BUY'
        
        # Sell when RSI exits overbought zone
        if prev_rsi >= self.params['overbought'] and last_rsi < self.params['overbought']:
            return 'SELL'
        
        return None
    
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """Check exit conditions"""
        if len(current_data) < self.params['rsi_period']:
            return False
        
        df = self.generate_signals(current_data)
        last_rsi = df['rsi'].iloc[-1]
        
        # Exit long if RSI becomes overbought
        if position['type'] == 'BUY' and last_rsi >= self.params['overbought']:
            return True
        
        # Exit short if RSI becomes oversold
        if position['type'] == 'SELL' and last_rsi <= self.params['oversold']:
            return True
        
        return False

