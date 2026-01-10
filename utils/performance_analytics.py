"""
Performance Analytics Module
Comprehensive performance metrics and reporting for trading strategies
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class PerformanceAnalytics:
    """Advanced performance analytics and reporting"""
    
    def __init__(self):
        self.trades = []
        self.equity_curve = []
        self.daily_returns = []
        
    def record_trade(self, trade: Dict):
        """Record a completed trade"""
        self.trades.append(trade)
    
    def record_equity(self, timestamp: datetime, equity: float):
        """Record equity snapshot"""
        self.equity_curve.append({
            'timestamp': timestamp,
            'equity': equity
        })
    
    def calculate_metrics(self, initial_balance: float) -> Dict:
        """Calculate comprehensive performance metrics"""
        if not self.trades:
            return self._empty_metrics(initial_balance)
        
        trades_df = pd.DataFrame(self.trades)
        
        # Basic metrics
        total_trades = len(trades_df)
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] < 0]
        
        win_rate = (len(winning_trades) / total_trades * 100) if total_trades > 0 else 0
        
        # P&L metrics
        total_pnl = trades_df['pnl'].sum()
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = abs(losing_trades['pnl'].mean()) if len(losing_trades) > 0 else 0
        largest_win = winning_trades['pnl'].max() if len(winning_trades) > 0 else 0
        largest_loss = losing_trades['pnl'].min() if len(losing_trades) > 0 else 0
        
        # Profit factor
        gross_profit = winning_trades['pnl'].sum() if len(winning_trades) > 0 else 0
        gross_loss = abs(losing_trades['pnl'].sum()) if len(losing_trades) > 0 else 0
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Risk metrics
        max_drawdown = self._calculate_max_drawdown()
        max_drawdown_duration = self._calculate_max_drawdown_duration()
        
        # Return metrics
        final_balance = initial_balance + total_pnl
        total_return = (total_pnl / initial_balance) * 100 if initial_balance > 0 else 0
        
        # Calculate daily returns
        if self.equity_curve:
            equity_df = pd.DataFrame(self.equity_curve)
            equity_df['timestamp'] = pd.to_datetime(equity_df['timestamp'])
            equity_df = equity_df.set_index('timestamp')
            equity_df = equity_df.resample('D').last()
            equity_df['returns'] = equity_df['equity'].pct_change()
            self.daily_returns = equity_df['returns'].dropna().tolist()
        
        # Sharpe ratio
        sharpe_ratio = self._calculate_sharpe_ratio()
        
        # Sortino ratio (downside deviation)
        sortino_ratio = self._calculate_sortino_ratio()
        
        # Calmar ratio (return / max drawdown)
        calmar_ratio = (total_return / abs(max_drawdown)) if max_drawdown != 0 else 0
        
        # Expectancy
        expectancy = (win_rate / 100 * avg_win) - ((100 - win_rate) / 100 * avg_loss)
        
        # Recovery factor
        recovery_factor = gross_profit / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Trade duration statistics
        if 'entry_time' in trades_df.columns and 'exit_time' in trades_df.columns:
            trades_df['duration'] = pd.to_datetime(trades_df['exit_time']) - pd.to_datetime(trades_df['entry_time'])
            avg_duration = trades_df['duration'].mean()
        else:
            avg_duration = None
        
        return {
            'initial_balance': initial_balance,
            'final_balance': final_balance,
            'total_pnl': total_pnl,
            'total_return_pct': total_return,
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate_pct': win_rate,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'largest_win': largest_win,
            'largest_loss': largest_loss,
            'expectancy': expectancy,
            'max_drawdown_pct': max_drawdown,
            'max_drawdown_duration_days': max_drawdown_duration,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'recovery_factor': recovery_factor,
            'avg_trade_duration': str(avg_duration) if avg_duration else None
        }
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown percentage"""
        if not self.equity_curve:
            return 0.0
        
        equity_values = [e['equity'] for e in self.equity_curve]
        if not equity_values:
            return 0.0
        
        peak = equity_values[0]
        max_dd = 0.0
        
        for equity in equity_values:
            if equity > peak:
                peak = equity
            dd = ((peak - equity) / peak) * 100
            if dd > max_dd:
                max_dd = dd
        
        return max_dd
    
    def _calculate_max_drawdown_duration(self) -> int:
        """Calculate maximum drawdown duration in days"""
        if not self.equity_curve:
            return 0
        
        equity_df = pd.DataFrame(self.equity_curve)
        equity_df['timestamp'] = pd.to_datetime(equity_df['timestamp'])
        equity_df = equity_df.sort_values('timestamp')
        
        equity_df['peak'] = equity_df['equity'].expanding().max()
        equity_df['drawdown'] = ((equity_df['peak'] - equity_df['equity']) / equity_df['peak']) * 100
        
        # Find drawdown periods
        in_drawdown = equity_df['drawdown'] > 0
        drawdown_periods = []
        start_idx = None
        
        for i, in_dd in enumerate(in_drawdown):
            if in_dd and start_idx is None:
                start_idx = i
            elif not in_dd and start_idx is not None:
                duration = (equity_df.iloc[i]['timestamp'] - equity_df.iloc[start_idx]['timestamp']).days
                drawdown_periods.append(duration)
                start_idx = None
        
        return max(drawdown_periods) if drawdown_periods else 0
    
    def _calculate_sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """Calculate annualized Sharpe ratio"""
        if not self.daily_returns or len(self.daily_returns) < 2:
            return 0.0
        
        returns = np.array(self.daily_returns)
        excess_returns = returns - (risk_free_rate / 252)  # Daily risk-free rate
        
        if excess_returns.std() == 0:
            return 0.0
        
        sharpe = (excess_returns.mean() / excess_returns.std()) * np.sqrt(252)
        return sharpe
    
    def _calculate_sortino_ratio(self, risk_free_rate: float = 0.02) -> float:
        """Calculate Sortino ratio (downside deviation)"""
        if not self.daily_returns or len(self.daily_returns) < 2:
            return 0.0
        
        returns = np.array(self.daily_returns)
        excess_returns = returns - (risk_free_rate / 252)
        
        # Downside deviation (only negative returns)
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0:
            return 0.0
        
        downside_std = downside_returns.std()
        if downside_std == 0:
            return 0.0
        
        sortino = (excess_returns.mean() / downside_std) * np.sqrt(252)
        return sortino
    
    def _empty_metrics(self, initial_balance: float) -> Dict:
        """Return empty metrics structure"""
        return {
            'initial_balance': initial_balance,
            'final_balance': initial_balance,
            'total_pnl': 0,
            'total_return_pct': 0,
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate_pct': 0,
            'profit_factor': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'largest_win': 0,
            'largest_loss': 0,
            'expectancy': 0,
            'max_drawdown_pct': 0,
            'max_drawdown_duration_days': 0,
            'sharpe_ratio': 0,
            'sortino_ratio': 0,
            'calmar_ratio': 0,
            'recovery_factor': 0,
            'avg_trade_duration': None
        }
    
    def generate_report(self, initial_balance: float) -> str:
        """Generate formatted performance report"""
        metrics = self.calculate_metrics(initial_balance)
        
        report = f"""
{'='*60}
PERFORMANCE REPORT
{'='*60}

ACCOUNT METRICS:
  Initial Balance:      ${metrics['initial_balance']:,.2f}
  Final Balance:        ${metrics['final_balance']:,.2f}
  Total P&L:            ${metrics['total_pnl']:,.2f}
  Total Return:         {metrics['total_return_pct']:.2f}%

TRADE STATISTICS:
  Total Trades:          {metrics['total_trades']}
  Winning Trades:        {metrics['winning_trades']}
  Losing Trades:         {metrics['losing_trades']}
  Win Rate:              {metrics['win_rate_pct']:.2f}%
  Profit Factor:         {metrics['profit_factor']:.2f}
  Expectancy:            ${metrics['expectancy']:.2f}

P&L BREAKDOWN:
  Average Win:           ${metrics['avg_win']:.2f}
  Average Loss:          ${metrics['avg_loss']:.2f}
  Largest Win:           ${metrics['largest_win']:.2f}
  Largest Loss:          ${metrics['largest_loss']:.2f}

RISK METRICS:
  Max Drawdown:          {metrics['max_drawdown_pct']:.2f}%
  Max DD Duration:       {metrics['max_drawdown_duration_days']} days
  Recovery Factor:       {metrics['recovery_factor']:.2f}

RISK-ADJUSTED RETURNS:
  Sharpe Ratio:          {metrics['sharpe_ratio']:.2f}
  Sortino Ratio:         {metrics['sortino_ratio']:.2f}
  Calmar Ratio:          {metrics['calmar_ratio']:.2f}

{'='*60}
"""
        return report

