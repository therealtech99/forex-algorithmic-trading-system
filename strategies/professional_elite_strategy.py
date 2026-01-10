"""
Professional Elite Trading Strategy
Best-in-class strategy combining multiple advanced indicators and filters
Designed for professional forex trading with high win rate and risk management
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
import logging

from strategies.base_strategy import BaseStrategy
from utils.indicators import (
    calculate_atr, calculate_adx, calculate_bollinger_bands,
    calculate_macd, calculate_stochastic, detect_market_regime,
    calculate_ichimoku, calculate_cci, calculate_support_resistance
)

logger = logging.getLogger(__name__)

class ProfessionalEliteStrategy(BaseStrategy):
    """
    Professional Elite Strategy - Best-in-class trading system
    
    Features:
    - Multi-timeframe confluence (H4, H1, M15)
    - Multiple indicator confirmation (ADX, MACD, Bollinger, Stochastic, Ichimoku, CCI)
    - Market regime filtering
    - Support/Resistance levels
    - Volume/volatility analysis
    - Advanced entry/exit logic
    - Dynamic stop loss and take profit
    """
    
    def __init__(self, params: Dict = None):
        super().__init__("ProfessionalElite", params or {})
        
        # Timeframe parameters
        self.higher_tf = self.params.get('higher_tf', 240)      # H4 for major trend
        self.mid_tf = self.params.get('mid_tf', 60)              # H1 for trend confirmation
        self.lower_tf = self.params.get('lower_tf', 15)         # M15 for entry
        
        # ADX parameters
        self.adx_period = self.params.get('adx_period', 14)
        self.adx_threshold = self.params.get('adx_threshold', 25)
        self.adx_strong_threshold = self.params.get('adx_strong_threshold', 30)
        
        # MACD parameters
        self.macd_fast = self.params.get('macd_fast', 12)
        self.macd_slow = self.params.get('macd_slow', 26)
        self.macd_signal = self.params.get('macd_signal', 9)
        
        # Bollinger Bands
        self.bb_period = self.params.get('bb_period', 20)
        self.bb_std = self.params.get('bb_std', 2.0)
        
        # Stochastic
        self.stoch_period = self.params.get('stoch_period', 14)
        self.stoch_smooth = self.params.get('stoch_smooth', 3)
        
        # Ichimoku
        self.use_ichimoku = self.params.get('use_ichimoku', True)
        
        # CCI
        self.cci_period = self.params.get('cci_period', 20)
        self.cci_overbought = self.params.get('cci_overbought', 100)
        self.cci_oversold = self.params.get('cci_oversold', -100)
        
        # Risk management
        self.stop_loss_atr_mult = self.params.get('stop_loss_atr_mult', 1.5)
        self.take_profit_atr_mult = self.params.get('take_profit_atr_mult', 2.5)
        self.min_risk_reward = self.params.get('min_risk_reward', 1.5)
        
        # Entry filters
        self.require_multiple_confirmations = self.params.get('require_multiple_confirmations', True)
        self.min_confirmation_count = self.params.get('min_confirmation_count', 4)  # Need 4+ confirmations
        
        # Market regime
        self.trade_trending_only = self.params.get('trade_trending_only', True)
        self.trade_ranging = self.params.get('trade_ranging', False)
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals for backtesting"""
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0
        signals['close'] = data['close']
        
        if len(data) < 100:
            return signals
        
        # Calculate all indicators
        indicators = self._calculate_all_indicators(data)
        
        for i in range(100, len(data)):
            current_data = data.iloc[:i+1]
            signal = self._evaluate_entry_signal(current_data, indicators, i)
            signals.loc[signals.index[i], 'signal'] = signal
        
        return signals
    
    def _calculate_all_indicators(self, data: pd.DataFrame) -> Dict:
        """Calculate all technical indicators"""
        indicators = {}
        
        # ATR
        indicators['atr'] = calculate_atr(data, period=14)
        
        # ADX
        indicators['adx'], indicators['plus_di'], indicators['minus_di'] = calculate_adx(
            data, period=self.adx_period
        )
        
        # MACD
        indicators['macd'], indicators['macd_signal'], indicators['macd_hist'] = calculate_macd(
            data, fast=self.macd_fast, slow=self.macd_slow, signal=self.macd_signal
        )
        
        # Bollinger Bands
        indicators['bb_upper'], indicators['bb_middle'], indicators['bb_lower'] = calculate_bollinger_bands(
            data, period=self.bb_period, num_std=self.bb_std
        )
        
        # Stochastic
        indicators['stoch_k'], indicators['stoch_d'] = calculate_stochastic(
            data, k_period=self.stoch_period, d_period=self.stoch_smooth
        )
        
        # CCI
        indicators['cci'] = calculate_cci(data, period=self.cci_period)
        
        # Ichimoku
        if self.use_ichimoku:
            ichimoku = calculate_ichimoku(data)
            indicators.update(ichimoku)
        
        # Support/Resistance
        indicators['support'], indicators['resistance'] = calculate_support_resistance(data)
        
        return indicators
    
    def should_enter(self, data: pd.DataFrame, higher_tf_data: pd.DataFrame = None,
                    mid_tf_data: pd.DataFrame = None) -> Optional[str]:
        """
        Check if we should enter a trade with professional-grade filtering
        """
        if len(data) < 100:
            return None
        
        # Detect market regime
        regime = detect_market_regime(data, lookback=50)
        if self.trade_trending_only and regime not in ["TRENDING", "TRENDING_VOLATILE"]:
            return None
        if not self.trade_ranging and regime == "RANGING":
            return None
        
        # Calculate indicators
        indicators = self._calculate_all_indicators(data)
        
        # Get current values
        current_idx = len(data) - 1
        current_price = data['close'].iloc[current_idx]
        
        # Check ADX (trend strength)
        adx = indicators['adx'].iloc[current_idx] if len(indicators['adx']) > current_idx else 0
        if pd.isna(adx) or adx < self.adx_threshold:
            return None
        
        plus_di = indicators['plus_di'].iloc[current_idx]
        minus_di = indicators['minus_di'].iloc[current_idx]
        
        # Determine trend direction
        trend_up = plus_di > minus_di
        trend_down = minus_di > plus_di
        
        if not (trend_up or trend_down):
            return None
        
        # Get higher timeframe trend (if available)
        higher_tf_trend = None
        if higher_tf_data is not None and len(higher_tf_data) >= 20:
            higher_indicators = self._calculate_all_indicators(higher_tf_data)
            if len(higher_indicators['adx']) > 0:
                higher_adx = higher_indicators['adx'].iloc[-1]
                higher_plus_di = higher_indicators['plus_di'].iloc[-1]
                higher_minus_di = higher_indicators['minus_di'].iloc[-1]
                
                if not pd.isna(higher_adx) and higher_adx > self.adx_threshold:
                    if higher_plus_di > higher_minus_di:
                        higher_tf_trend = 'UP'
                    elif higher_minus_di > higher_plus_di:
                        higher_tf_trend = 'DOWN'
        
        # Get mid timeframe trend (if available)
        mid_tf_trend = None
        if mid_tf_data is not None and len(mid_tf_data) >= 20:
            mid_indicators = self._calculate_all_indicators(mid_tf_data)
            if len(mid_indicators['adx']) > 0:
                mid_adx = mid_indicators['adx'].iloc[-1]
                mid_plus_di = mid_indicators['plus_di'].iloc[-1]
                mid_minus_di = mid_indicators['minus_di'].iloc[-1]
                
                if not pd.isna(mid_adx) and mid_adx > self.adx_threshold:
                    if mid_plus_di > mid_minus_di:
                        mid_tf_trend = 'UP'
                    elif mid_minus_di > mid_plus_di:
                        mid_tf_trend = 'DOWN'
        
        # Count confirmations for BUY
        buy_confirmations = 0
        sell_confirmations = 0
        
        # MACD confirmation
        macd = indicators['macd'].iloc[current_idx]
        macd_signal = indicators['macd_signal'].iloc[current_idx]
        macd_hist = indicators['macd_hist'].iloc[current_idx]
        
        if trend_up and macd > macd_signal and macd_hist > 0:
            buy_confirmations += 1
        elif trend_down and macd < macd_signal and macd_hist < 0:
            sell_confirmations += 1
        
        # Bollinger Bands confirmation
        bb_upper = indicators['bb_upper'].iloc[current_idx]
        bb_lower = indicators['bb_lower'].iloc[current_idx]
        bb_middle = indicators['bb_middle'].iloc[current_idx]
        
        if trend_up and current_price <= bb_lower:
            buy_confirmations += 1  # Oversold in uptrend
        elif trend_down and current_price >= bb_upper:
            sell_confirmations += 1  # Overbought in downtrend
        
        # Stochastic confirmation
        stoch_k = indicators['stoch_k'].iloc[current_idx]
        stoch_d = indicators['stoch_d'].iloc[current_idx]
        
        if trend_up and stoch_k < 30 and stoch_d < 30:
            buy_confirmations += 1  # Oversold
        elif trend_down and stoch_k > 70 and stoch_d > 70:
            sell_confirmations += 1  # Overbought
        
        # CCI confirmation
        cci = indicators['cci'].iloc[current_idx]
        if not pd.isna(cci):
            if trend_up and cci < self.cci_oversold:
                buy_confirmations += 1
            elif trend_down and cci > self.cci_overbought:
                sell_confirmations += 1
        
        # Ichimoku confirmation
        if self.use_ichimoku:
            tenkan = indicators['tenkan_sen'].iloc[current_idx]
            kijun = indicators['kijun_sen'].iloc[current_idx]
            senkou_a = indicators['senkou_span_a'].iloc[current_idx]
            senkou_b = indicators['senkou_span_b'].iloc[current_idx]
            
            if not pd.isna(tenkan) and not pd.isna(kijun):
                if trend_up and current_price > tenkan and tenkan > kijun:
                    buy_confirmations += 1
                elif trend_down and current_price < tenkan and tenkan < kijun:
                    sell_confirmations += 1
            
            if not pd.isna(senkou_a) and not pd.isna(senkou_b):
                cloud_top = max(senkou_a, senkou_b)
                cloud_bottom = min(senkou_a, senkou_b)
                if trend_up and current_price > cloud_top:
                    buy_confirmations += 1
                elif trend_down and current_price < cloud_bottom:
                    sell_confirmations += 1
        
        # Support/Resistance confirmation
        support = indicators.get('support')
        resistance = indicators.get('resistance')
        if support is not None and resistance is not None:
            try:
                support_val = support if isinstance(support, (int, float)) else support.iloc[current_idx] if hasattr(support, 'iloc') else float(support)
                resistance_val = resistance if isinstance(resistance, (int, float)) else resistance.iloc[current_idx] if hasattr(resistance, 'iloc') else float(resistance)
                if not (pd.isna(support_val) or pd.isna(resistance_val)):
                    price_range = abs(resistance_val - support_val)
                    if price_range > 0:
                        if trend_up and abs(current_price - support_val) < price_range * 0.1:
                            buy_confirmations += 1  # Near support
                        elif trend_down and abs(current_price - resistance_val) < price_range * 0.1:
                            sell_confirmations += 1  # Near resistance
            except:
                pass  # Skip if calculation fails
        
        # Higher timeframe alignment
        if higher_tf_trend == 'UP':
            buy_confirmations += 1
        elif higher_tf_trend == 'DOWN':
            sell_confirmations += 1
        
        # Mid timeframe alignment
        if mid_tf_trend == 'UP':
            buy_confirmations += 1
        elif mid_tf_trend == 'DOWN':
            sell_confirmations += 1
        
        # Strong ADX bonus
        if adx > self.adx_strong_threshold:
            if trend_up:
                buy_confirmations += 1
            elif trend_down:
                sell_confirmations += 1
        
        # Entry decision
        if self.require_multiple_confirmations:
            min_confirmations = self.min_confirmation_count
        else:
            min_confirmations = 3
        
        if buy_confirmations >= min_confirmations and trend_up:
            # Verify risk/reward
            atr = indicators['atr'].iloc[current_idx]
            if not pd.isna(atr) and atr > 0:
                stop_loss = current_price - (atr * self.stop_loss_atr_mult)
                take_profit = current_price + (atr * self.take_profit_atr_mult)
                risk_reward = (take_profit - current_price) / (current_price - stop_loss)
                
                if risk_reward >= self.min_risk_reward:
                    logger.info(f"BUY signal: {buy_confirmations} confirmations, R:R={risk_reward:.2f}")
                    return 'BUY'
        
        if sell_confirmations >= min_confirmations and trend_down:
            # Verify risk/reward
            atr = indicators['atr'].iloc[current_idx]
            if not pd.isna(atr) and atr > 0:
                stop_loss = current_price + (atr * self.stop_loss_atr_mult)
                take_profit = current_price - (atr * self.take_profit_atr_mult)
                risk_reward = (current_price - take_profit) / (stop_loss - current_price)
                
                if risk_reward >= self.min_risk_reward:
                    logger.info(f"SELL signal: {sell_confirmations} confirmations, R:R={risk_reward:.2f}")
                    return 'SELL'
        
        return None
    
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """Check if we should exit a position"""
        if len(current_data) < 50:
            return False
        
        indicators = self._calculate_all_indicators(current_data)
        current_idx = len(current_data) - 1
        position_type = position.get('type', 'BUY')
        
        # Check for trend reversal
        adx = indicators['adx'].iloc[current_idx]
        plus_di = indicators['plus_di'].iloc[current_idx]
        minus_di = indicators['minus_di'].iloc[current_idx]
        
        if position_type == 'BUY':
            # Exit if trend reverses
            if minus_di > plus_di:
                logger.info("Exit: Trend reversal detected")
                return True
            
            # Exit if ADX weakens significantly
            if adx < self.adx_threshold * 0.7:
                logger.info("Exit: Trend strength weakening")
                return True
            
            # Exit if MACD reverses
            macd = indicators['macd'].iloc[current_idx]
            macd_signal = indicators['macd_signal'].iloc[current_idx]
            if macd < macd_signal:
                logger.info("Exit: MACD reversal")
                return True
        else:  # SELL
            if plus_di > minus_di:
                logger.info("Exit: Trend reversal detected")
                return True
            
            if adx < self.adx_threshold * 0.7:
                logger.info("Exit: Trend strength weakening")
                return True
            
            macd = indicators['macd'].iloc[current_idx]
            macd_signal = indicators['macd_signal'].iloc[current_idx]
            if macd > macd_signal:
                logger.info("Exit: MACD reversal")
                return True
        
        return False
    
    def calculate_stop_loss(self, entry_price: float, order_type: str,
                           atr: float = None, atr_multiplier: float = None) -> float:
        """Calculate stop loss using ATR"""
        if atr is None or atr_multiplier is None:
            atr_multiplier = self.stop_loss_atr_mult
            atr = entry_price * 0.001
        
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
    
    def _evaluate_entry_signal(self, data: pd.DataFrame, indicators: Dict, idx: int) -> int:
        """Evaluate entry signal for backtesting"""
        if idx < 100:
            return 0
        
        current_price = data['close'].iloc[idx]
        adx = indicators['adx'].iloc[idx]
        
        if pd.isna(adx) or adx < self.adx_threshold:
            return 0
        
        plus_di = indicators['plus_di'].iloc[idx]
        minus_di = indicators['minus_di'].iloc[idx]
        
        trend_up = plus_di > minus_di
        trend_down = minus_di > plus_di
        
        if not (trend_up or trend_down):
            return 0
        
        buy_confirmations = 0
        sell_confirmations = 0
        
        # Count confirmations (simplified for backtesting)
        macd = indicators['macd'].iloc[idx]
        macd_signal = indicators['macd_signal'].iloc[idx]
        
        if trend_up and macd > macd_signal:
            buy_confirmations += 2
        elif trend_down and macd < macd_signal:
            sell_confirmations += 2
        
        bb_lower = indicators['bb_lower'].iloc[idx]
        bb_upper = indicators['bb_upper'].iloc[idx]
        
        if trend_up and current_price <= bb_lower:
            buy_confirmations += 1
        elif trend_down and current_price >= bb_upper:
            sell_confirmations += 1
        
        stoch_k = indicators['stoch_k'].iloc[idx]
        if trend_up and stoch_k < 30:
            buy_confirmations += 1
        elif trend_down and stoch_k > 70:
            sell_confirmations += 1
        
        if buy_confirmations >= self.min_confirmation_count:
            return 1
        elif sell_confirmations >= self.min_confirmation_count:
            return -1
        
        return 0

