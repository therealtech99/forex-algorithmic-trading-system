"""
Backtesting Engine
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime
import logging

from strategies.base_strategy import BaseStrategy
from risk_manager import RiskManager

logger = logging.getLogger(__name__)

class Backtester:
    """Backtesting engine for trading strategies"""
    
    def __init__(self, strategy: BaseStrategy, initial_balance: float = 10000,
                 risk_per_trade: float = 0.02):
        self.strategy = strategy
        self.initial_balance = initial_balance
        self.risk_per_trade = risk_per_trade
        self.positions = []
        self.closed_trades = []
        self.equity_curve = []
        
    def run(self, data: pd.DataFrame, symbol: str = "EURUSD") -> Dict:
        """
        Run backtest on historical data
        """
        balance = self.initial_balance
        equity = balance
        self.equity_curve = [{'time': data.iloc[0]['time'], 'equity': balance}]
        
        # Generate signals
        signals_df = self.strategy.generate_signals(data)
        
        for i in range(len(signals_df)):
            current_row = signals_df.iloc[i]
            current_price = current_row['close']
            current_time = current_row['time']
            
            # Check for exit signals on open positions
            for pos in self.positions[:]:
                exit_signal = self.strategy.should_exit(pos, signals_df.iloc[:i+1])
                
                if exit_signal:
                    # Close position
                    exit_price = current_price
                    pnl = self._calculate_pnl(pos, exit_price)
                    balance += pnl
                    equity = balance
                    
                    trade = {
                        'entry_time': pos['entry_time'],
                        'exit_time': current_time,
                        'symbol': symbol,
                        'type': pos['type'],
                        'entry_price': pos['entry_price'],
                        'exit_price': exit_price,
                        'volume': pos['volume'],
                        'pnl': pnl,
                        'return_pct': (pnl / pos['cost']) * 100
                    }
                    self.closed_trades.append(trade)
                    self.positions.remove(pos)
            
            # Check for entry signals
            if current_row['signal'] != 0:
                risk_manager = RiskManager(balance, self.risk_per_trade)
                
                if risk_manager.can_open_position(len(self.positions)):
                    order_type = 'BUY' if current_row['signal'] == 1 else 'SELL'
                    entry_price = current_price
                    
                    stop_loss = self.strategy.calculate_stop_loss(
                        entry_price, order_type, 
                        self.strategy.params.get('stop_loss_pips', 50)
                    )
                    
                    lot_size = risk_manager.calculate_position_size(entry_price, stop_loss, balance)
                    cost = lot_size * 100000 * entry_price * 0.0001  # Simplified cost calculation
                    
                    if cost <= balance:
                        position = {
                            'entry_time': current_time,
                            'symbol': symbol,
                            'type': order_type,
                            'entry_price': entry_price,
                            'stop_loss': stop_loss,
                            'volume': lot_size,
                            'cost': cost
                        }
                        self.positions.append(position)
                        balance -= cost
                        equity = balance + sum(self._calculate_pnl(p, current_price) for p in self.positions)
            
            # Update equity curve
            if len(self.positions) > 0:
                equity = balance + sum(self._calculate_pnl(p, current_price) for p in self.positions)
            
            self.equity_curve.append({
                'time': current_time,
                'equity': equity
            })
        
        # Close any remaining positions at the end
        final_price = signals_df.iloc[-1]['close']
        for pos in self.positions:
            pnl = self._calculate_pnl(pos, final_price)
            balance += pnl
            
            trade = {
                'entry_time': pos['entry_time'],
                'exit_time': signals_df.iloc[-1]['time'],
                'symbol': symbol,
                'type': pos['type'],
                'entry_price': pos['entry_price'],
                'exit_price': final_price,
                'volume': pos['volume'],
                'pnl': pnl,
                'return_pct': (pnl / pos['cost']) * 100
            }
            self.closed_trades.append(trade)
        
        return self._generate_report(balance)
    
    def _calculate_pnl(self, position: Dict, current_price: float) -> float:
        """Calculate profit/loss for a position"""
        if position['type'] == 'BUY':
            pnl = (current_price - position['entry_price']) * position['volume'] * 100000
        else:
            pnl = (position['entry_price'] - current_price) * position['volume'] * 100000
        
        return pnl
    
    def _generate_report(self, final_balance: float) -> Dict:
        """Generate backtest report"""
        if len(self.closed_trades) == 0:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'total_return': 0,
                'sharpe_ratio': 0
            }
        
        trades_df = pd.DataFrame(self.closed_trades)
        
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] < 0]
        
        total_return = ((final_balance - self.initial_balance) / self.initial_balance) * 100
        win_rate = (len(winning_trades) / len(trades_df)) * 100 if len(trades_df) > 0 else 0
        
        avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = abs(losing_trades['pnl'].mean()) if len(losing_trades) > 0 else 0
        profit_factor = (winning_trades['pnl'].sum() / abs(losing_trades['pnl'].sum())) if len(losing_trades) > 0 and losing_trades['pnl'].sum() != 0 else 0
        
        # Calculate Sharpe ratio (simplified)
        returns = trades_df['return_pct'].values
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if len(returns) > 1 and returns.std() > 0 else 0
        
        max_drawdown = self._calculate_max_drawdown()
        
        return {
            'initial_balance': self.initial_balance,
            'final_balance': final_balance,
            'total_return': total_return,
            'total_trades': len(trades_df),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'trades': self.closed_trades
        }
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown"""
        if len(self.equity_curve) == 0:
            return 0
        
        equity_values = [e['equity'] for e in self.equity_curve]
        peak = equity_values[0]
        max_dd = 0
        
        for equity in equity_values:
            if equity > peak:
                peak = equity
            dd = ((peak - equity) / peak) * 100
            if dd > max_dd:
                max_dd = dd
        
        return max_dd

