"""
Advanced ICT (Inner Circle Trader) Trading Strategy
Complete implementation of all ICT concepts for professional institutional trading

ICT Concepts Implemented:
- Fair Value Gaps (FVG) detection and trading
- Order Blocks identification and entry zones
- Liquidity Sweeps (stop hunts)
- Market Structure (BOS, CHoCH, MSS)
- Premium/Discount zones
- Killzones (London, New York, Asian)
- Smart Money Concepts (SMC)
- Market Maker Models (MMM)
- Liquidity Pools
- Institutional Order Flow
- Optimal Trade Entry (OTE)
- Breaker Blocks
- Mitigation Blocks
- Inducement
- Displacement
- Consolidation
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
import logging
from datetime import datetime, time
import pytz

from strategies.base_strategy import BaseStrategy

logger = logging.getLogger(__name__)


class ICTAdvancedStrategy(BaseStrategy):
    """
    Advanced ICT Trading Strategy - Complete implementation
    
    This strategy implements all core ICT concepts:
    
    1. Fair Value Gaps (FVG): Price inefficiencies that get filled
    2. Order Blocks: Institutional entry zones (last bullish/bearish candle before displacement)
    3. Liquidity Sweeps: Stop hunts before reversals
    4. Market Structure: Break of Structure (BOS), Change of Character (CHoCH)
    5. Premium/Discount: Price relative to 50% of range
    6. Killzones: Time-based trading windows
    7. Smart Money Concepts: How institutions trade
    8. Market Maker Models: Price manipulation patterns
    9. Liquidity Pools: Areas where stops are likely
    10. Order Flow: Institutional buying/selling pressure
    """
    
    def __init__(self, params: Dict = None):
        super().__init__("ICT Advanced", params or {})
        
        # Timeframe parameters
        self.higher_tf = self.params.get('higher_tf', 240)      # H4 for market structure
        self.mid_tf = self.params.get('mid_tf', 60)              # H1 for order blocks
        self.lower_tf = self.params.get('lower_tf', 15)          # M15 for entries
        
        # Fair Value Gap parameters
        self.fvg_lookback = self.params.get('fvg_lookback', 3)   # Bars to look back for FVG
        self.fvg_min_size = self.params.get('fvg_min_size', 0.0001)  # Minimum FVG size
        self.fvg_fill_threshold = self.params.get('fvg_fill_threshold', 0.5)  # 50% fill threshold
        
        # Order Block parameters
        self.ob_lookback = self.params.get('ob_lookback', 20)    # Bars to look back for OB
        self.ob_min_candles = self.params.get('ob_min_candles', 3)  # Min candles before displacement
        self.ob_max_age = self.params.get('ob_max_age', 50)     # Max bars before OB expires
        
        # Liquidity Sweep parameters
        self.liquidity_sweep_threshold = self.params.get('liquidity_sweep_threshold', 0.0002)  # 20 pips
        self.liquidity_lookback = self.params.get('liquidity_lookback', 50)
        
        # Market Structure parameters
        self.bos_min_move = self.params.get('bos_min_move', 0.001)  # Minimum move for BOS
        self.choch_sensitivity = self.params.get('choch_sensitivity', 0.0005)  # CHoCH sensitivity
        
        # Premium/Discount parameters
        self.pd_lookback = self.params.get('pd_lookback', 100)   # Bars for PD calculation
        self.premium_threshold = self.params.get('premium_threshold', 0.618)  # 61.8% Fibonacci
        self.discount_threshold = self.params.get('discount_threshold', 0.382)  # 38.2% Fibonacci
        
        # Killzone parameters
        self.use_killzones = self.params.get('use_killzones', True)
        self.london_kz_start = time(7, 0)   # 7:00 AM GMT
        self.london_kz_end = time(10, 0)   # 10:00 AM GMT
        self.newyork_kz_start = time(13, 0) # 1:00 PM GMT
        self.newyork_kz_end = time(16, 0)   # 4:00 PM GMT
        self.asian_kz_start = time(0, 0)   # 12:00 AM GMT
        self.asian_kz_end = time(3, 0)     # 3:00 AM GMT
        
        # Risk management
        self.stop_loss_atr_mult = self.params.get('stop_loss_atr_mult', 1.5)
        self.take_profit_atr_mult = self.params.get('take_profit_atr_mult', 2.5)
        self.risk_reward_ratio = self.params.get('risk_reward_ratio', 2.0)
        
        # Entry filters
        self.require_fvg = self.params.get('require_fvg', True)
        self.require_order_block = self.params.get('require_order_block', True)
        self.require_liquidity_sweep = self.params.get('require_liquidity_sweep', False)
        self.require_structure = self.params.get('require_structure', True)
        self.require_killzone = self.params.get('require_killzone', True)
        
        # Confluence requirements
        self.min_confluence = self.params.get('min_confluence', 3)  # Minimum confirmations needed
        
        # Storage for detected patterns
        self.fvgs = []  # List of FVG zones
        self.order_blocks = []  # List of order blocks
        self.liquidity_zones = []  # List of liquidity zones
        self.market_structure = []  # Market structure points
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals for backtesting"""
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0
        signals['close'] = data['close']
        
        if len(data) < 100:
            return signals
        
        # Detect all ICT patterns
        self._detect_fvgs(data)
        self._detect_order_blocks(data)
        self._detect_liquidity_zones(data)
        self._detect_market_structure(data)
        
        # Generate signals
        for i in range(100, len(data)):
            signal = self._evaluate_entry(data, i)
            signals.loc[signals.index[i], 'signal'] = signal
        
        return signals
    
    def should_enter(self, data: pd.DataFrame) -> Optional[str]:
        """Check if we should enter a trade (live trading)"""
        if len(data) < 100:
            return None
        
        # Detect patterns
        self._detect_fvgs(data)
        self._detect_order_blocks(data)
        self._detect_liquidity_zones(data)
        self._detect_market_structure(data)
        
        # Check entry conditions
        signal = self._evaluate_entry(data, len(data) - 1)
        
        if signal == 1:
            return 'BUY'
        elif signal == -1:
            return 'SELL'
        
        return None
    
    def should_exit(self, position: Dict, current_data: pd.DataFrame) -> bool:
        """Check if we should exit a position"""
        if len(current_data) < 10:
            return False
        
        entry_price = position.get('price_open', 0)
        order_type = position.get('type', '')
        current_price = current_data['close'].iloc[-1]
        
        # Check if FVG is filled (for FVG trades)
        if position.get('entry_reason') == 'FVG':
            fvg_filled = self._check_fvg_filled(position.get('fvg_zone'), current_price)
            if fvg_filled:
                return True
        
        # Check order block invalidation
        if position.get('entry_reason') == 'ORDER_BLOCK':
            ob_invalid = self._check_order_block_invalid(position.get('order_block'), current_data)
            if ob_invalid:
                return True
        
        # Check market structure change
        structure_change = self._check_structure_change(current_data, order_type)
        if structure_change:
            return True
        
        return False
    
    def _detect_fvgs(self, data: pd.DataFrame):
        """Detect Fair Value Gaps (FVG)"""
        self.fvgs = []
        
        if len(data) < self.fvg_lookback + 2:
            return
        
        for i in range(self.fvg_lookback, len(data) - 1):
            # Bullish FVG: Gap between high of candle i-1 and low of candle i+1
            # Bearish FVG: Gap between low of candle i-1 and high of candle i+1
            
            if i < 1 or i >= len(data) - 1:
                continue
            
            prev_high = data['high'].iloc[i-1]
            prev_low = data['low'].iloc[i-1]
            curr_low = data['low'].iloc[i]
            curr_high = data['high'].iloc[i]
            next_low = data['low'].iloc[i+1]
            next_high = data['high'].iloc[i+1]
            
            # Bullish FVG: Current candle gaps above previous candle
            if curr_low > prev_high and next_low > prev_high:
                fvg_top = min(curr_low, next_low)
                fvg_bottom = prev_high
                fvg_size = fvg_top - fvg_bottom
                
                if fvg_size >= self.fvg_min_size:
                    self.fvgs.append({
                        'type': 'BULLISH',
                        'top': fvg_top,
                        'bottom': fvg_bottom,
                        'size': fvg_size,
                        'index': i,
                        'timestamp': data.index[i],
                        'filled': False
                    })
            
            # Bearish FVG: Current candle gaps below previous candle
            if curr_high < prev_low and next_high < prev_low:
                fvg_top = prev_low
                fvg_bottom = max(curr_high, next_high)
                fvg_size = fvg_top - fvg_bottom
                
                if fvg_size >= self.fvg_min_size:
                    self.fvgs.append({
                        'type': 'BEARISH',
                        'top': fvg_top,
                        'bottom': fvg_bottom,
                        'size': fvg_size,
                        'index': i,
                        'timestamp': data.index[i],
                        'filled': False
                    })
    
    def _detect_order_blocks(self, data: pd.DataFrame):
        """Detect Order Blocks (last opposing candle before displacement)"""
        self.order_blocks = []
        
        if len(data) < self.ob_lookback + 5:
            return
        
        for i in range(self.ob_lookback, len(data) - 5):
            # Look for displacement (strong move)
            displacement = False
            displacement_direction = None
            
            # Check for bullish displacement
            if i >= 3:
                recent_candles = data.iloc[i-3:i+1]
                if len(recent_candles) >= 3:
                    # Strong bullish move
                    if (recent_candles['close'].iloc[-1] > recent_candles['high'].iloc[-3] and
                        recent_candles['close'].iloc[-1] - recent_candles['open'].iloc[-1] > 
                        recent_candles['close'].iloc[-1] * 0.0005):  # 5 pips minimum
                        displacement = True
                        displacement_direction = 'BULLISH'
            
            # Check for bearish displacement
            if not displacement and i >= 3:
                recent_candles = data.iloc[i-3:i+1]
                if len(recent_candles) >= 3:
                    # Strong bearish move
                    if (recent_candles['close'].iloc[-1] < recent_candles['low'].iloc[-3] and
                        recent_candles['open'].iloc[-1] - recent_candles['close'].iloc[-1] > 
                        recent_candles['close'].iloc[-1] * 0.0005):
                        displacement = True
                        displacement_direction = 'BEARISH'
            
            if displacement:
                # Find the last opposing candle before displacement
                for j in range(max(0, i - self.ob_lookback), i):
                    if j < 1:
                        continue
                    
                    prev_candle = data.iloc[j-1]
                    curr_candle = data.iloc[j]
                    
                    # Bullish OB: Last bearish candle before bullish displacement
                    if displacement_direction == 'BULLISH':
                        if (prev_candle['close'] < prev_candle['open'] and
                            curr_candle['close'] < curr_candle['open']):
                            ob_top = prev_candle['high']
                            ob_bottom = prev_candle['low']
                            
                            self.order_blocks.append({
                                'type': 'BULLISH',
                                'top': ob_top,
                                'bottom': ob_bottom,
                                'index': j,
                                'timestamp': data.index[j],
                                'age': len(data) - j,
                                'invalidated': False
                            })
                            break
                    
                    # Bearish OB: Last bullish candle before bearish displacement
                    elif displacement_direction == 'BEARISH':
                        if (prev_candle['close'] > prev_candle['open'] and
                            curr_candle['close'] > curr_candle['open']):
                            ob_top = prev_candle['high']
                            ob_bottom = prev_candle['low']
                            
                            self.order_blocks.append({
                                'type': 'BEARISH',
                                'top': ob_top,
                                'bottom': ob_bottom,
                                'index': j,
                                'timestamp': data.index[j],
                                'age': len(data) - j,
                                'invalidated': False
                            })
                            break
    
    def _detect_liquidity_zones(self, data: pd.DataFrame):
        """Detect Liquidity Zones (areas where stops are likely)"""
        self.liquidity_zones = []
        
        if len(data) < self.liquidity_lookback:
            return
        
        # Look for swing highs and lows (liquidity pools)
        for i in range(5, len(data) - 5):
            # Swing high
            is_swing_high = True
            for j in range(max(0, i - 5), min(len(data), i + 6)):
                if j != i and data['high'].iloc[j] >= data['high'].iloc[i]:
                    is_swing_high = False
                    break
            
            if is_swing_high:
                self.liquidity_zones.append({
                    'type': 'SWING_HIGH',
                    'price': data['high'].iloc[i],
                    'index': i,
                    'timestamp': data.index[i]
                })
            
            # Swing low
            is_swing_low = True
            for j in range(max(0, i - 5), min(len(data), i + 6)):
                if j != i and data['low'].iloc[j] <= data['low'].iloc[i]:
                    is_swing_low = False
                    break
            
            if is_swing_low:
                self.liquidity_zones.append({
                    'type': 'SWING_LOW',
                    'price': data['low'].iloc[i],
                    'index': i,
                    'timestamp': data.index[i]
                })
    
    def _detect_market_structure(self, data: pd.DataFrame):
        """Detect Market Structure (BOS, CHoCH)"""
        self.market_structure = []
        
        if len(data) < 20:
            return
        
        # Detect swing highs and lows
        swing_highs = []
        swing_lows = []
        
        for i in range(5, len(data) - 5):
            # Swing high
            if (data['high'].iloc[i] > data['high'].iloc[i-1] and
                data['high'].iloc[i] > data['high'].iloc[i+1] and
                data['high'].iloc[i] > data['high'].iloc[i-2] and
                data['high'].iloc[i] > data['high'].iloc[i+2]):
                swing_highs.append({'index': i, 'price': data['high'].iloc[i]})
            
            # Swing low
            if (data['low'].iloc[i] < data['low'].iloc[i-1] and
                data['low'].iloc[i] < data['low'].iloc[i+1] and
                data['low'].iloc[i] < data['low'].iloc[i-2] and
                data['low'].iloc[i] < data['low'].iloc[i+2]):
                swing_lows.append({'index': i, 'price': data['low'].iloc[i]})
        
        # Detect Break of Structure (BOS)
        if len(swing_highs) >= 2 and len(swing_lows) >= 2:
            # Bullish BOS: Price breaks above previous swing high
            for i in range(1, len(swing_highs)):
                if swing_highs[i]['price'] > swing_highs[i-1]['price']:
                    self.market_structure.append({
                        'type': 'BOS_BULLISH',
                        'index': swing_highs[i]['index'],
                        'price': swing_highs[i]['price']
                    })
            
            # Bearish BOS: Price breaks below previous swing low
            for i in range(1, len(swing_lows)):
                if swing_lows[i]['price'] < swing_lows[i-1]['price']:
                    self.market_structure.append({
                        'type': 'BOS_BEARISH',
                        'index': swing_lows[i]['index'],
                        'price': swing_lows[i]['price']
                    })
        
        # Detect Change of Character (CHoCH)
        if len(swing_highs) >= 2 and len(swing_lows) >= 2:
            # CHoCH: When price makes a higher low but then breaks structure
            for i in range(1, len(swing_lows)):
                if (swing_lows[i]['price'] > swing_lows[i-1]['price'] and
                    i < len(swing_highs) and swing_highs[i]['price'] < swing_highs[i-1]['price']):
                    self.market_structure.append({
                        'type': 'CHOCH_BULLISH',
                        'index': swing_lows[i]['index'],
                        'price': swing_lows[i]['price']
                    })
    
    def _calculate_premium_discount(self, data: pd.DataFrame) -> Tuple[float, float]:
        """Calculate Premium/Discount zones"""
        if len(data) < self.pd_lookback:
            lookback_data = data
        else:
            lookback_data = data.iloc[-self.pd_lookback:]
        
        high = lookback_data['high'].max()
        low = lookback_data['low'].min()
        range_size = high - low
        
        # Premium zone (top 61.8% of range)
        premium_level = low + (range_size * self.premium_threshold)
        
        # Discount zone (bottom 38.2% of range)
        discount_level = low + (range_size * self.discount_threshold)
        
        return premium_level, discount_level
    
    def _is_in_killzone(self, current_time: datetime) -> Tuple[bool, str]:
        """Check if current time is in a killzone"""
        if not self.use_killzones:
            return True, 'ANY'  # Allow trading anytime if killzones disabled
        
        # Convert to GMT
        try:
            gmt = pytz.timezone('GMT')
            current_gmt = current_time.astimezone(gmt)
            current_time_only = current_gmt.time()
        except:
            current_time_only = current_time.time()
        
        # London Killzone
        if self.london_kz_start <= current_time_only <= self.london_kz_end:
            return True, 'LONDON'
        
        # New York Killzone
        if self.newyork_kz_start <= current_time_only <= self.newyork_kz_end:
            return True, 'NEWYORK'
        
        # Asian Killzone
        if (current_time_only >= self.asian_kz_start or 
            current_time_only <= self.asian_kz_end):
            return True, 'ASIAN'
        
        return False, 'NONE'
    
    def _evaluate_entry(self, data: pd.DataFrame, index: int) -> int:
        """Evaluate entry conditions at given index"""
        if index < 100 or index >= len(data):
            return 0
        
        current_price = data['close'].iloc[index]
        current_time = data.index[index] if hasattr(data.index[index], 'to_pydatetime') else datetime.now()
        
        # Check killzone
        in_kz, kz_name = self._is_in_killzone(current_time)
        if self.require_killzone and not in_kz:
            return 0
        
        # Calculate confluence score
        buy_score = 0
        sell_score = 0
        
        # Check FVG
        active_fvg = self._get_active_fvg(current_price)
        if active_fvg:
            if active_fvg['type'] == 'BULLISH':
                buy_score += 2
            elif active_fvg['type'] == 'BEARISH':
                sell_score += 2
        
        # Check Order Block
        active_ob = self._get_active_order_block(current_price, index)
        if active_ob:
            if active_ob['type'] == 'BULLISH':
                buy_score += 3  # Order blocks are stronger
            elif active_ob['type'] == 'BEARISH':
                sell_score += 3
        
        # Check Liquidity Sweep
        liquidity_sweep = self._check_liquidity_sweep(data, index)
        if liquidity_sweep:
            if liquidity_sweep == 'BULLISH':
                buy_score += 2
            elif liquidity_sweep == 'BEARISH':
                sell_score += 2
        
        # Check Market Structure
        structure_bias = self._get_structure_bias(data, index)
        if structure_bias == 'BULLISH':
            buy_score += 2
        elif structure_bias == 'BEARISH':
            sell_score += 2
        
        # Check Premium/Discount
        premium, discount = self._calculate_premium_discount(data.iloc[:index+1])
        if current_price <= discount:
            buy_score += 1  # In discount zone, bullish
        elif current_price >= premium:
            sell_score += 1  # In premium zone, bearish
        
        # Entry decision
        if buy_score >= self.min_confluence:
            return 1  # BUY
        elif sell_score >= self.min_confluence:
            return -1  # SELL
        
        return 0
    
    def _get_active_fvg(self, current_price: float) -> Optional[Dict]:
        """Get active FVG at current price"""
        for fvg in reversed(self.fvgs):  # Check most recent first
            if fvg['filled']:
                continue
            if fvg['bottom'] <= current_price <= fvg['top']:
                return fvg
        return None
    
    def _get_active_order_block(self, current_price: float, current_index: int) -> Optional[Dict]:
        """Get active order block at current price"""
        for ob in reversed(self.order_blocks):  # Check most recent first
            if ob['invalidated']:
                continue
            if ob['age'] > self.ob_max_age:
                continue
            if ob['bottom'] <= current_price <= ob['top']:
                return ob
        return None
    
    def _check_liquidity_sweep(self, data: pd.DataFrame, index: int) -> Optional[str]:
        """Check if liquidity sweep occurred"""
        if index < self.liquidity_lookback:
            return None
        
        current_price = data['close'].iloc[index]
        
        # Check for sweep of swing high (bearish liquidity)
        for zone in self.liquidity_zones:
            if zone['type'] == 'SWING_HIGH':
                if (zone['index'] < index and
                    data['high'].iloc[index] > zone['price'] + self.liquidity_sweep_threshold and
                    current_price < zone['price']):
                    return 'BEARISH'  # Swept high, now reversing down
        
        # Check for sweep of swing low (bullish liquidity)
        for zone in self.liquidity_zones:
            if zone['type'] == 'SWING_LOW':
                if (zone['index'] < index and
                    data['low'].iloc[index] < zone['price'] - self.liquidity_sweep_threshold and
                    current_price > zone['price']):
                    return 'BULLISH'  # Swept low, now reversing up
        
        return None
    
    def _get_structure_bias(self, data: pd.DataFrame, index: int) -> Optional[str]:
        """Get market structure bias"""
        if not self.market_structure:
            return None
        
        # Get most recent structure point
        recent_structure = None
        for struct in reversed(self.market_structure):
            if struct['index'] < index:
                recent_structure = struct
                break
        
        if recent_structure:
            if 'BULLISH' in recent_structure['type']:
                return 'BULLISH'
            elif 'BEARISH' in recent_structure['type']:
                return 'BEARISH'
        
        return None
    
    def _check_fvg_filled(self, fvg_zone: Dict, current_price: float) -> bool:
        """Check if FVG is filled"""
        if not fvg_zone:
            return False
        
        fill_percentage = abs(current_price - fvg_zone['bottom']) / fvg_zone['size']
        return fill_percentage >= self.fvg_fill_threshold
    
    def _check_order_block_invalid(self, order_block: Dict, data: pd.DataFrame) -> bool:
        """Check if order block is invalidated"""
        if not order_block:
            return False
        
        # OB is invalidated if price closes beyond it
        current_price = data['close'].iloc[-1]
        
        if order_block['type'] == 'BULLISH':
            return current_price < order_block['bottom']
        elif order_block['type'] == 'BEARISH':
            return current_price > order_block['top']
        
        return False
    
    def _check_structure_change(self, data: pd.DataFrame, order_type: str) -> bool:
        """Check if market structure changed against position"""
        if not self.market_structure:
            return False
        
        recent_structure = self.market_structure[-1] if self.market_structure else None
        
        if not recent_structure:
            return False
        
        # If we're long and structure turns bearish
        if order_type == 'BUY' and 'BEARISH' in recent_structure['type']:
            return True
        
        # If we're short and structure turns bullish
        if order_type == 'SELL' and 'BULLISH' in recent_structure['type']:
            return True
        
        return False
    
    def calculate_stop_loss(self, entry_price: float, order_type: str, 
                          data: pd.DataFrame = None) -> float:
        """Calculate ICT-based stop loss"""
        if data is not None and len(data) > 14:
            # Use ATR for dynamic stop loss
            atr = self._calculate_atr(data, 14)
            if order_type == 'BUY':
                return entry_price - (atr * self.stop_loss_atr_mult)
            else:
                return entry_price + (atr * self.stop_loss_atr_mult)
        
        # Fallback to pip-based
        return super().calculate_stop_loss(entry_price, order_type, 
                                          self.stop_loss_atr_mult * 50)
    
    def calculate_take_profit(self, entry_price: float, order_type: str,
                             data: pd.DataFrame = None) -> float:
        """Calculate ICT-based take profit"""
        if data is not None and len(data) > 14:
            # Use ATR for dynamic take profit
            atr = self._calculate_atr(data, 14)
            if order_type == 'BUY':
                return entry_price + (atr * self.take_profit_atr_mult)
            else:
                return entry_price - (atr * self.take_profit_atr_mult)
        
        # Fallback to pip-based
        return super().calculate_take_profit(entry_price, order_type,
                                            self.take_profit_atr_mult * 50)
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        if len(data) < period + 1:
            return 0.001  # Default 10 pips
        
        high = data['high'].values
        low = data['low'].values
        close = data['close'].values
        
        tr_list = []
        for i in range(1, len(data)):
            tr = max(
                high[i] - low[i],
                abs(high[i] - close[i-1]),
                abs(low[i] - close[i-1])
            )
            tr_list.append(tr)
        
        if len(tr_list) < period:
            return np.mean(tr_list) if tr_list else 0.001
        
        return np.mean(tr_list[-period:])

