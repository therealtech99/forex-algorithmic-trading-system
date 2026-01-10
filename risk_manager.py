"""
Advanced Risk Management Module
Includes Kelly Criterion, Volatility-based sizing, Correlation analysis, and Portfolio-level risk
"""
from typing import Dict, List, Optional, Tuple
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class RiskManager:
    """Advanced risk management for trading operations"""
    
    def __init__(self, account_balance: float, risk_per_trade: float = 0.02,
                 max_positions: int = 3, max_daily_loss: float = 0.05,
                 max_drawdown: float = 0.15, use_kelly: bool = False,
                 kelly_fraction: float = 0.25, volatility_lookback: int = 20):
        self.account_balance = account_balance
        self.initial_balance = account_balance
        self.risk_per_trade = risk_per_trade
        self.max_positions = max_positions
        self.max_daily_loss = max_daily_loss
        self.max_drawdown = max_drawdown
        self.daily_pnl = 0.0
        self.peak_balance = account_balance
        self.use_kelly = use_kelly
        self.kelly_fraction = kelly_fraction  # Fraction of Kelly to use (for safety)
        self.volatility_lookback = volatility_lookback
        
        # Portfolio tracking
        self.positions = {}
        self.trade_history = []
        self.correlation_matrix = None
        
    def calculate_position_size(self, entry_price: float, stop_loss: float,
                               account_balance: float = None,
                               volatility: float = None,
                               win_rate: float = None,
                               avg_win: float = None,
                               avg_loss: float = None) -> float:
        """
        Calculate position size using multiple methods:
        1. Fixed risk percentage (default)
        2. Kelly Criterion (if win_rate, avg_win, avg_loss provided)
        3. Volatility-based sizing (if volatility provided)
        """
        if account_balance is None:
            account_balance = self.account_balance
        
        risk_amount = account_balance * self.risk_per_trade
        price_diff = abs(entry_price - stop_loss)
        
        if price_diff == 0:
            logger.warning("Stop loss equals entry price, using default lot size")
            return 0.01
        
        pip_value = 0.0001
        pips = price_diff / pip_value
        
        # Base position size calculation
        base_lot_size = risk_amount / (pips * 10)
        
        # Apply Kelly Criterion if enabled and statistics available
        if self.use_kelly and win_rate is not None and avg_win is not None and avg_loss is not None:
            kelly_size = self._calculate_kelly_size(win_rate, avg_win, avg_loss, account_balance, price_diff)
            base_lot_size = min(base_lot_size, kelly_size * self.kelly_fraction)
            logger.info(f"Kelly-adjusted position size: {base_lot_size:.2f} lots")
        
        # Apply volatility adjustment if available
        if volatility is not None:
            base_lot_size = self._adjust_for_volatility(base_lot_size, volatility)
            logger.info(f"Volatility-adjusted position size: {base_lot_size:.2f} lots")
        
        # Ensure minimum lot size and round
        lot_size = max(0.01, round(base_lot_size, 2))
        
        logger.info(f"Final position size: {lot_size} lots for risk: ${risk_amount:.2f}")
        return lot_size
    
    def _calculate_kelly_size(self, win_rate: float, avg_win: float, 
                              avg_loss: float, balance: float, price_diff: float) -> float:
        """
        Calculate position size using Kelly Criterion
        Kelly % = W - [(1-W) / R]
        where W = win rate, R = avg_win / avg_loss
        """
        if avg_loss == 0:
            return 0.01
        
        win_loss_ratio = abs(avg_win / avg_loss)
        kelly_percent = win_rate - ((1 - win_rate) / win_loss_ratio)
        
        # Ensure Kelly is positive and reasonable (max 25% of account)
        kelly_percent = max(0, min(kelly_percent, 0.25))
        
        risk_amount = balance * kelly_percent
        pip_value = 0.0001
        pips = price_diff / pip_value
        lot_size = risk_amount / (pips * 10)
        
        logger.info(f"Kelly percentage: {kelly_percent*100:.2f}%, Kelly lot size: {lot_size:.2f}")
        return lot_size
    
    def _adjust_for_volatility(self, base_lot_size: float, volatility: float) -> float:
        """
        Adjust position size based on volatility
        Higher volatility = smaller position size
        """
        # Normalize volatility (assuming typical ATR values)
        normalized_vol = volatility / 0.001  # Normalize to typical pip movement
        
        # Inverse relationship: higher vol = smaller size
        # Scale factor between 0.5 and 1.5
        vol_factor = 1.0 / (1.0 + normalized_vol)
        vol_factor = max(0.5, min(1.5, vol_factor))
        
        return base_lot_size * vol_factor
    
    def calculate_portfolio_risk(self, positions: List[Dict], 
                                 correlation_matrix: pd.DataFrame = None) -> Dict:
        """
        Calculate portfolio-level risk metrics including:
        - Total exposure
        - Correlation-adjusted risk
        - Portfolio VaR (Value at Risk)
        """
        if not positions:
            return {
                'total_exposure': 0,
                'portfolio_var': 0,
                'correlation_risk': 0,
                'diversification_ratio': 1.0
            }
        
        total_exposure = sum(pos.get('notional_value', 0) for pos in positions)
        
        # Calculate portfolio VaR (simplified)
        individual_var = sum(pos.get('var', 0) for pos in positions)
        
        # Adjust for correlation if matrix provided
        correlation_risk = individual_var
        if correlation_matrix is not None and len(positions) > 1:
            # Simplified correlation adjustment
            symbols = [pos['symbol'] for pos in positions]
            if all(s in correlation_matrix.index for s in symbols):
                avg_correlation = correlation_matrix.loc[symbols, symbols].values.mean()
                correlation_risk = individual_var * (1 + avg_correlation)
        
        diversification_ratio = individual_var / correlation_risk if correlation_risk > 0 else 1.0
        
        return {
            'total_exposure': total_exposure,
            'portfolio_var': correlation_risk,
            'correlation_risk': correlation_risk,
            'diversification_ratio': diversification_ratio,
            'position_count': len(positions)
        }
    
    def check_correlation_limits(self, new_symbol: str, existing_positions: List[Dict],
                                 max_correlation: float = 0.7) -> bool:
        """
        Check if adding a new position would exceed correlation limits
        """
        if not existing_positions:
            return True
        
        existing_symbols = [pos['symbol'] for pos in existing_positions]
        
        # If correlation matrix available, check actual correlations
        if self.correlation_matrix is not None:
            if new_symbol in self.correlation_matrix.index:
                for symbol in existing_symbols:
                    if symbol in self.correlation_matrix.index:
                        correlation = abs(self.correlation_matrix.loc[new_symbol, symbol])
                        if correlation > max_correlation:
                            logger.warning(f"High correlation ({correlation:.2f}) between {new_symbol} and {symbol}")
                            return False
        
        # Simple heuristic: check for same currency pairs
        new_base = new_symbol[:3]
        new_quote = new_symbol[3:]
        
        for pos in existing_positions:
            symbol = pos['symbol']
            existing_base = symbol[:3]
            existing_quote = symbol[3:]
            
            # High correlation if same base or quote currency
            if new_base == existing_base or new_quote == existing_quote:
                if new_symbol != symbol:
                    logger.warning(f"Potential correlation between {new_symbol} and {symbol}")
        
        return True
    
    def can_open_position(self, current_positions: int, account_balance: float = None,
                         new_symbol: str = None, existing_positions: List[Dict] = None) -> bool:
        """Check if we can open a new position with advanced checks"""
        if account_balance is None:
            account_balance = self.account_balance
        
        # Check max positions
        if current_positions >= self.max_positions:
            logger.warning(f"Max positions ({self.max_positions}) reached")
            return False
        
        # Check daily loss limit
        if self.daily_pnl <= -abs(self.initial_balance * self.max_daily_loss):
            logger.warning(f"Daily loss limit reached: {self.daily_pnl:.2f}")
            return False
        
        # Check drawdown
        if account_balance < self.peak_balance * (1 - self.max_drawdown):
            logger.warning(f"Max drawdown limit reached")
            return False
        
        # Check correlation limits
        if new_symbol and existing_positions:
            if not self.check_correlation_limits(new_symbol, existing_positions):
                logger.warning(f"Correlation limit check failed for {new_symbol}")
                return False
        
        return True
    
    def update_daily_pnl(self, pnl: float):
        """Update daily P&L"""
        self.daily_pnl += pnl
    
    def update_balance(self, new_balance: float):
        """Update account balance and track peak"""
        self.account_balance = new_balance
        if new_balance > self.peak_balance:
            self.peak_balance = new_balance
    
    def record_trade(self, trade: Dict):
        """Record a completed trade for statistics"""
        self.trade_history.append(trade)
        
        # Keep only last 100 trades for performance
        if len(self.trade_history) > 100:
            self.trade_history = self.trade_history[-100:]
    
    def get_trade_statistics(self) -> Dict:
        """Get statistics from trade history for Kelly Criterion"""
        if not self.trade_history:
            return {
                'win_rate': None,
                'avg_win': None,
                'avg_loss': None,
                'total_trades': 0
            }
        
        trades_df = pd.DataFrame(self.trade_history)
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] < 0]
        
        win_rate = len(winning_trades) / len(trades_df) if len(trades_df) > 0 else 0
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = abs(losing_trades['pnl'].mean()) if len(losing_trades) > 0 else 0
        
        return {
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'total_trades': len(trades_df),
            'profit_factor': (winning_trades['pnl'].sum() / abs(losing_trades['pnl'].sum())) 
                            if len(losing_trades) > 0 and losing_trades['pnl'].sum() != 0 else 0
        }
    
    def update_correlation_matrix(self, symbols: List[str], price_data: Dict[str, pd.DataFrame]):
        """
        Update correlation matrix from price data
        price_data: dict of {symbol: DataFrame with 'close' column}
        """
        if len(symbols) < 2:
            return
        
        returns_dict = {}
        for symbol in symbols:
            if symbol in price_data and 'close' in price_data[symbol].columns:
                returns_dict[symbol] = price_data[symbol]['close'].pct_change().dropna()
        
        if len(returns_dict) >= 2:
            returns_df = pd.DataFrame(returns_dict)
            self.correlation_matrix = returns_df.corr()
            logger.info("Correlation matrix updated")
    
    def reset_daily_stats(self):
        """Reset daily statistics (call at start of new trading day)"""
        self.daily_pnl = 0.0
        self.initial_balance = self.account_balance
    
    def get_risk_metrics(self) -> Dict:
        """Get current risk metrics"""
        drawdown = (self.peak_balance - self.account_balance) / self.peak_balance if self.peak_balance > 0 else 0
        trade_stats = self.get_trade_statistics()
        
        return {
            'account_balance': self.account_balance,
            'peak_balance': self.peak_balance,
            'drawdown': drawdown,
            'daily_pnl': self.daily_pnl,
            'daily_loss_limit': self.initial_balance * self.max_daily_loss,
            'max_drawdown_limit': self.max_drawdown,
            'trade_statistics': trade_stats,
            'positions_count': len(self.positions)
        }
