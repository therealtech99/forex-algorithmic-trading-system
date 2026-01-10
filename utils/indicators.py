"""
Advanced Technical Indicators
Professional-grade indicators for forex trading
"""
import pandas as pd
import numpy as np
from typing import Optional, Tuple

def calculate_atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
    """Average True Range - measures volatility"""
    high = data['high']
    low = data['low']
    close = data['close']
    
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    
    return atr

def calculate_adx(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Average Directional Index - measures trend strength
    Returns: (ADX, +DI, -DI)
    """
    high = data['high']
    low = data['low']
    close = data['close']
    
    # Calculate True Range
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # Calculate Directional Movement
    plus_dm = high.diff()
    minus_dm = -low.diff()
    
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    # Smooth TR and DM
    atr = tr.rolling(window=period).mean()
    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
    
    # Calculate DX and ADX
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = dx.rolling(window=period).mean()
    
    return adx, plus_di, minus_di

def calculate_bollinger_bands(data: pd.DataFrame, period: int = 20, 
                               num_std: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Bollinger Bands
    Returns: (upper_band, middle_band, lower_band)
    """
    close = data['close']
    middle = close.rolling(window=period).mean()
    std = close.rolling(window=period).std()
    
    upper = middle + (std * num_std)
    lower = middle - (std * num_std)
    
    return upper, middle, lower

def calculate_macd(data: pd.DataFrame, fast: int = 12, slow: int = 26, 
                   signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    MACD (Moving Average Convergence Divergence)
    Returns: (MACD line, Signal line, Histogram)
    """
    close = data['close']
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram

def calculate_stochastic(data: pd.DataFrame, k_period: int = 14, 
                        d_period: int = 3) -> Tuple[pd.Series, pd.Series]:
    """
    Stochastic Oscillator
    Returns: (%K, %D)
    """
    high = data['high']
    low = data['low']
    close = data['close']
    
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()
    
    k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
    d_percent = k_percent.rolling(window=d_period).mean()
    
    return k_percent, d_percent

def calculate_ichimoku(data: pd.DataFrame) -> dict:
    """
    Ichimoku Cloud
    Returns dictionary with all Ichimoku components
    """
    high = data['high']
    low = data['low']
    close = data['close']
    
    # Tenkan-sen (Conversion Line)
    period1_high = high.rolling(window=9).max()
    period1_low = low.rolling(window=9).min()
    tenkan_sen = (period1_high + period1_low) / 2
    
    # Kijun-sen (Base Line)
    period2_high = high.rolling(window=26).max()
    period2_low = low.rolling(window=26).min()
    kijun_sen = (period2_high + period2_low) / 2
    
    # Senkou Span A (Leading Span A)
    senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(26)
    
    # Senkou Span B (Leading Span B)
    period3_high = high.rolling(window=52).max()
    period3_low = low.rolling(window=52).min()
    senkou_span_b = ((period3_high + period3_low) / 2).shift(26)
    
    # Chikou Span (Lagging Span)
    chikou_span = close.shift(-26)
    
    return {
        'tenkan_sen': tenkan_sen,
        'kijun_sen': kijun_sen,
        'senkou_span_a': senkou_span_a,
        'senkou_span_b': senkou_span_b,
        'chikou_span': chikou_span
    }

def calculate_fibonacci_retracement(high: float, low: float) -> dict:
    """
    Calculate Fibonacci retracement levels
    """
    diff = high - low
    return {
        'level_0': high,
        'level_236': high - (diff * 0.236),
        'level_382': high - (diff * 0.382),
        'level_500': high - (diff * 0.500),
        'level_618': high - (diff * 0.618),
        'level_786': high - (diff * 0.786),
        'level_100': low
    }

def calculate_support_resistance(data: pd.DataFrame, window: int = 20) -> Tuple[float, float]:
    """
    Identify support and resistance levels using local minima and maxima
    """
    close = data['close']
    high = data['high']
    low = data['low']
    
    # Find local maxima (resistance)
    resistance = high.rolling(window=window, center=True).max()
    resistance_level = resistance.max()
    
    # Find local minima (support)
    support = low.rolling(window=window, center=True).min()
    support_level = support.min()
    
    return support_level, resistance_level

def calculate_momentum(data: pd.DataFrame, period: int = 10) -> pd.Series:
    """Momentum indicator"""
    close = data['close']
    return close.diff(period)

def calculate_cci(data: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Commodity Channel Index
    """
    high = data['high']
    low = data['low']
    close = data['close']
    
    tp = (high + low + close) / 3  # Typical Price
    sma_tp = tp.rolling(window=period).mean()
    mad = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
    
    cci = (tp - sma_tp) / (0.015 * mad)
    return cci

def detect_market_regime(data: pd.DataFrame, lookback: int = 50) -> str:
    """
    Detect market regime: Trending, Ranging, Volatile
    """
    close = data['close']
    returns = close.pct_change()
    
    # Calculate volatility
    volatility = returns.rolling(window=lookback).std()
    
    # Calculate trend strength (using ADX)
    adx, _, _ = calculate_adx(data, period=14)
    current_adx = adx.iloc[-1] if not adx.empty else 0
    
    # Determine regime
    if pd.isna(current_adx):
        return "UNKNOWN"
    
    if current_adx > 25:
        if volatility.iloc[-1] > volatility.rolling(window=lookback).mean().iloc[-1] * 1.5:
            return "TRENDING_VOLATILE"
        return "TRENDING"
    elif volatility.iloc[-1] > volatility.rolling(window=lookback).mean().iloc[-1] * 1.5:
        return "VOLATILE"
    else:
        return "RANGING"

