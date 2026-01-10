"""
Advanced Multi-Timeframe Strategy
Combines multiple timeframes and advanced indicators for professional trading
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging

from strategies.base_strategy import BaseStrategy
from utils.indicators import (
    calculate_atr, calculate_adx, calculate_bollinger_bands,
    calculate_macd, calculate_stochastic, detect_market_regime
)

logger = logging.getLogger(__name__)

class AdvancedMultiTimeframeStrategy(BaseStrategy):
    """
    Advanced strategy using multiple timeframes and indicators:
    - Higher timeframe for trend direction
    - Lower timeframe for entry timing
    - ADX for trend strength
    - Bollinger Bands for volatility
    - MACD for momentum
    - Stochastic for overbought/oversold
    """
    
    def __init__(self, params: Dict = None):
        super().__init__("AdvancedMultiTimeframe", params)
        self.params = params or {}
        
        # Strategy parameters
        self.higher_tf_period = self.params.get('higher_tf_period', 60)  # H1
        self.lower_tf_period = self.params.get('lower_tf_period', 15)    # M15
        self.adx_period = self.params.get('adx_period', 14)
        self.adx_threshold = self.params.get('adx_threshold', 25)
        self.bb_period = self.params.get('bb_period', 20)
        self.bb_std = self.params.get('bb_std', 2.0)
        self.macd_fast = self.params.get('macd_fast', 12)
        self.macd_slow = self.params.get('macd_slow', 26)
        self.stoch_period = self.params.get('stoch_period', 14)
        self.stop_loss_atr_mult = self.params.get('stop_loss_atr_mult', 2.0)
        self.take_profit_atr_mult = self.params.get('take_profit_atr_mult', 3.0)
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals"""
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0
        signals['close'] = data['close']
        
        # Calculate indicators
        atr = calculate_atr(data, period=14)
        adx, plus_di, minus_di = calculate_adx(data, period=self.adx_period)
        bb_upper, bb_middle, bb_lower = calculate_bollinger_bands(
            data, period=self.bb_period, num_std=self.bb_std
        )
        macd, macd_signal, macd_hist = calculate_macd(
            data, fast=self.macd_fast, slow=self.macd_slow
        )
        stoch_k, stoch_d = calculate_stochastic(data, k_period=self.stoch_period)
        
        # Generate signals
        for i in range(len(data)):
            if i < 50:  # Need enough data
                continue
            
            # Trend direction from ADX
            trend_up = plus_di.iloc[i] > minus_di.iloc[i]
            trend_down = plus_di.iloc[i] < minus_di.iloc[i]
            strong_trend = adx.iloc[i] > self.adx_threshold
            
            # MACD signals
            macd_bullish = macd.iloc[i] > macd_signal.iloc[i] and macd_hist.iloc[i] > 0
            macd_bearish = macd.iloc[i] < macd_signal.iloc[i] and macd_hist.iloc[i] < 0
            
            # Bollinger Bands
            price = data['close'].iloc[i]
            bb_buy_signal = price <= bb_lower.iloc[i]
            bb_sell_signal = price >= bb_upper.iloc[i]
            
            # Stochastic
            stoch_oversold = stoch_k.iloc[i] < 20 and stoch_d.iloc[i] < 20
            stoch_overbought = stoch_k.iloc[i] > 80 and stoch_d.iloc[i] > 80
            
            # Entry logic
            if strong_trend and trend_up:
                if macd_bullish and (bb_buy_signal or stoch_oversold):
                    signals.loc[signals.index[i], 'signal'] = 1  # BUY
            elif strong_trend and trend_down:
                if macd_bearish and (bb_sell_signal or stoch_overbought):
                    signals.loc[signals.index[i], 'signal'] = -1  # SELL
        
        return signals
    
    def should_enter(self, data: pd.DataFrame, higher_tf_data: pd.DataFrame = None) -> Optional[str]:
        """
        Check if we should enter a trade
        Uses higher timeframe for trend, lower timeframe for entry
        """
        if len(data) < 50:
            return None
        
        # Detect market regime
        regime = detect_market_regime(data)
        if regime == "RANGING" and not self.params.get('trade_ranging', False):
            return None
        
        # Calculate indicators
        atr = calculate_atr(data, period=14)
        if atr.iloc[-1] == 0 or pd.isna(atr.iloc[-1]):
            return None
        
        adx, plus_di, minus_di = calculate_adx(data, period=self.adx_period)
        if len(adx) == 0 or pd.isna(adx.iloc[-1]):
            return None
        
        bb_upper, bb_middle, bb_lower = calculate_bollinger_bands(
            data, period=self.bb_period, num_std=self.bb_std
        )
        macd, macd_signal, macd_hist = calculate_macd(
            data, fast=self.macd_fast, slow=self.macd_slow
        )
        stoch_k, stoch_d = calculate_stochastic(data, k_period=self.stoch_period)
        
        # Higher timeframe trend (if provided)
        higher_tf_trend = None
        if higher_tf_data is not None and len(higher_tf_data) >= 20:
            higher_adx, higher_plus_di, higher_minus_di = calculate_adx(
                higher_tf_data, period=self.adx_period
            )
            if len(higher_adx) > 0 and not pd.isna(higher_adx.iloc[-1]):
                if higher_plus_di.iloc[-1] > higher_minus_di.iloc[-1]:
                    higher_tf_trend = 'UP'
                elif higher_plus_di.iloc[-1] < higher_minus_di.iloc[-1]:
                    higher_tf_trend = 'DOWN'
        
        # Current values
        current_adx = adx.iloc[-1]
        current_price = data['close'].iloc[-1]
        current_macd = macd.iloc[-1]
        current_macd_signal = macd_signal.iloc[-1]
        current_macd_hist = macd_hist.iloc[-1]
        current_stoch_k = stoch_k.iloc[-1]
        current_stoch_d = stoch_d.iloc[-1]
        
        # Trend strength check
        if current_adx < self.adx_threshold:
            return None
        
        # BUY Signal
        trend_up = plus_di.iloc[-1] > minus_di.iloc[-1]
        macd_bullish = current_macd > current_macd_signal and current_macd_hist > 0
        bb_buy = current_price <= bb_lower.iloc[-1]
        stoch_oversold = current_stoch_k < 20 and current_stoch_d < 20
        
        if trend_up and macd_bullish:
            # Higher timeframe confirmation
            if higher_tf_trend is None or higher_tf_trend == 'UP':
                if bb_buy or stoch_oversold:
                    logger.info(f"BUY signal: ADX={current_adx:.2f}, MACD bullish, Entry trigger")
                    return 'BUY'
        
        # SELL Signal
        trend_down = plus_di.iloc[-1] < minus_di.iloc[-1]
        macd_bearish = current_macd < current_macd_signal and current_macd_hist < 0
        bb_sell = current_price >= bb_upper.iloc[-1]
        stoch_overbought = current_stoch_k > 80 and current_stoch_d > 80
        
        if trend_down and macd_bearish:
            # Higher timeframe confirmation
            if higher_tf_trend is None or higher_tf_trend == 'DOWN':
                if bb_sell or stoch_overbought:
                    logger.info(f"SELL signal: ADX={current_adx:.2f}, MACD bearish, Entry trigger")
                    return 'SELL'
        
        return None
    
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """Check if we should exit a position"""
        if len(current_data) < 20:
            return False
        
        # Calculate indicators
        adx, plus_di, minus_di = calculate_adx(current_data, period=self.adx_period)
        macd, macd_signal, macd_hist = calculate_macd(
            current_data, fast=self.macd_fast, slow=self.macd_slow
        )
        
        if len(adx) == 0 or pd.isna(adx.iloc[-1]):
            return False
        
        position_type = position.get('type', 'BUY')
        current_price = current_data['close'].iloc[-1]
        entry_price = position.get('entry_price', position.get('price_open', current_price))
        
        # Exit on trend reversal
        if position_type == 'BUY':
            trend_reversal = plus_di.iloc[-1] < minus_di.iloc[-1]
            macd_reversal = macd.iloc[-1] < macd_signal.iloc[-1]
            if trend_reversal or macd_reversal:
                logger.info("Exit signal: Trend reversal detected")
                return True
        else:  # SELL
            trend_reversal = plus_di.iloc[-1] > minus_di.iloc[-1]
            macd_reversal = macd.iloc[-1] > macd_signal.iloc[-1]
            if trend_reversal or macd_reversal:
                logger.info("Exit signal: Trend reversal detected")
                return True
        
        # Exit on ADX weakening (trend losing strength)
        if adx.iloc[-1] < self.adx_threshold * 0.7:
            logger.info("Exit signal: Trend strength weakening")
            return True
        
        return False
    
    def calculate_stop_loss(self, entry_price: float, order_type: str, 
                           atr: float = None, atr_multiplier: float = None) -> float:
        """Calculate stop loss using ATR"""
        if atr is None or atr_multiplier is None:
            atr_multiplier = self.stop_loss_atr_mult
            # Default ATR if not provided
            atr = entry_price * 0.001  # Rough estimate
        
        stop_loss_pips = (atr * atr_multiplier) / 0.0001
        
        if order_type == 'BUY':
            return entry_price - (atr * atr_multiplier)
        else:
            return entry_price + (atr * atr_multiplier)
    
    def calculate_take_profit(self, entry_price: float, order_type: str,
                             atr: float = None, atr_multiplier: float = None) -> float:
        """Calculate take profit using ATR"""
        if atr is None or atr_multiplier is None:
            atr_multiplier = self.take_profit_atr_mult
            atr = entry_price * 0.001
        
        if order_type == 'BUY':
            return entry_price + (atr * atr_multiplier)
        else:
            return entry_price - (atr * atr_multiplier)

