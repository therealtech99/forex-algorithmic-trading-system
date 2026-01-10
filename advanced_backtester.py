"""
Advanced Backtesting Engine
Includes walk-forward analysis and Monte Carlo simulation
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from itertools import product

from strategies.base_strategy import BaseStrategy
from risk_manager import RiskManager
from utils.performance_analytics import PerformanceAnalytics

logger = logging.getLogger(__name__)

class AdvancedBacktester:
    """
    Advanced backtesting with:
    - Walk-forward optimization
    - Monte Carlo simulation
    - Parameter optimization
    - Out-of-sample testing
    """
    
    def __init__(self, strategy_class, initial_balance: float = 10000,
                 risk_per_trade: float = 0.02):
        self.strategy_class = strategy_class
        self.initial_balance = initial_balance
        self.risk_per_trade = risk_per_trade
        self.performance_analytics = PerformanceAnalytics()
        
    def run_backtest(self, data: pd.DataFrame, symbol: str,
                    strategy_params: Dict = None) -> Dict:
        """Run standard backtest"""
        strategy = self.strategy_class(strategy_params or {})
        risk_manager = RiskManager(self.initial_balance, self.risk_per_trade)
        
        balance = self.initial_balance
        equity = balance
        positions = []
        closed_trades = []
        equity_curve = []
        
        # Generate signals
        signals_df = strategy.generate_signals(data)
        
        for i in range(len(signals_df)):
            current_row = signals_df.iloc[i]
            current_price = current_row['close']
            current_time = current_row['time']
            
            # Update equity curve
            if positions:
                unrealized_pnl = sum(self._calculate_pnl(pos, current_price) for pos in positions)
                equity = balance + unrealized_pnl
            else:
                equity = balance
            
            equity_curve.append({
                'timestamp': current_time,
                'equity': equity
            })
            self.performance_analytics.record_equity(current_time, equity)
            
            # Check exits
            for pos in positions[:]:
                exit_signal = strategy.should_exit(pos, signals_df.iloc[:i+1])
                
                if exit_signal:
                    exit_price = current_price
                    pnl = self._calculate_pnl(pos, exit_price)
                    balance += pnl
                    
                    trade = {
                        'entry_time': pos['entry_time'],
                        'exit_time': current_time,
                        'symbol': symbol,
                        'type': pos['type'],
                        'entry_price': pos['entry_price'],
                        'exit_price': exit_price,
                        'volume': pos['volume'],
                        'pnl': pnl,
                        'return_pct': (pnl / pos['cost']) * 100 if pos['cost'] > 0 else 0
                    }
                    closed_trades.append(trade)
                    self.performance_analytics.record_trade(trade)
                    positions.remove(pos)
            
            # Check entries
            if current_row['signal'] != 0:
                if risk_manager.can_open_position(len(positions)):
                    order_type = 'BUY' if current_row['signal'] == 1 else 'SELL'
                    entry_price = current_price
                    
                    stop_loss = strategy.calculate_stop_loss(
                        entry_price, order_type,
                        strategy.params.get('stop_loss_pips', 50)
                    )
                    
                    lot_size = risk_manager.calculate_position_size(
                        entry_price, stop_loss, balance
                    )
                    cost = lot_size * 100000 * entry_price * 0.0001
                    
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
                        positions.append(position)
                        balance -= cost
        
        # Close remaining positions
        if positions and len(signals_df) > 0:
            final_price = signals_df.iloc[-1]['close']
            for pos in positions:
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
                    'return_pct': (pnl / pos['cost']) * 100 if pos['cost'] > 0 else 0
                }
                closed_trades.append(trade)
                self.performance_analytics.record_trade(trade)
        
        # Generate metrics
        metrics = self.performance_analytics.calculate_metrics(self.initial_balance)
        metrics['equity_curve'] = equity_curve
        metrics['trades'] = closed_trades
        
        return metrics
    
    def walk_forward_optimization(self, data: pd.DataFrame, symbol: str,
                                  param_grid: Dict, train_ratio: float = 0.7,
                                  n_periods: int = 5) -> Dict:
        """
        Walk-forward optimization
        Splits data into training and testing periods, optimizes on training, tests on out-of-sample
        """
        total_length = len(data)
        train_length = int(total_length * train_ratio)
        test_length = total_length - train_length
        period_length = test_length // n_periods
        
        results = []
        best_params_history = []
        
        for period in range(n_periods):
            # Define periods
            train_start = period * period_length
            train_end = train_start + train_length
            test_start = train_end
            test_end = min(test_start + period_length, total_length)
            
            if test_end <= test_start:
                break
            
            train_data = data.iloc[train_start:train_end]
            test_data = data.iloc[test_start:test_end]
            
            logger.info(f"Period {period+1}/{n_periods}: Training on {len(train_data)} bars, "
                       f"Testing on {len(test_data)} bars")
            
            # Optimize parameters on training data
            best_params = self._optimize_parameters(train_data, symbol, param_grid)
            best_params_history.append(best_params)
            
            # Test on out-of-sample data
            test_results = self.run_backtest(test_data, symbol, best_params)
            test_results['period'] = period + 1
            test_results['best_params'] = best_params
            results.append(test_results)
        
        # Aggregate results
        avg_return = np.mean([r['total_return_pct'] for r in results])
        avg_sharpe = np.mean([r['sharpe_ratio'] for r in results])
        avg_drawdown = np.mean([r['max_drawdown_pct'] for r in results])
        
        return {
            'period_results': results,
            'average_return': avg_return,
            'average_sharpe': avg_sharpe,
            'average_drawdown': avg_drawdown,
            'best_params_history': best_params_history,
            'consistency': self._calculate_consistency(results)
        }
    
    def _optimize_parameters(self, data: pd.DataFrame, symbol: str,
                           param_grid: Dict) -> Dict:
        """Optimize strategy parameters using grid search"""
        best_params = None
        best_sharpe = -np.inf
        
        # Generate all parameter combinations
        keys = param_grid.keys()
        values = param_grid.values()
        
        for combination in product(*values):
            params = dict(zip(keys, combination))
            
            try:
                result = self.run_backtest(data, symbol, params)
                sharpe = result.get('sharpe_ratio', -np.inf)
                
                if sharpe > best_sharpe:
                    best_sharpe = sharpe
                    best_params = params
            except Exception as e:
                logger.warning(f"Error testing parameters {params}: {e}")
                continue
        
        logger.info(f"Best parameters: {best_params}, Sharpe: {best_sharpe:.2f}")
        return best_params or {}
    
    def monte_carlo_simulation(self, trades: List[Dict], n_simulations: int = 1000,
                              confidence_level: float = 0.95) -> Dict:
        """
        Monte Carlo simulation of trading results
        Randomly samples trades to simulate different outcome sequences
        """
        if not trades:
            return {}
        
        pnl_values = [t['pnl'] for t in trades]
        final_balances = []
        
        for _ in range(n_simulations):
            # Randomly sample trades with replacement
            sampled_pnl = np.random.choice(pnl_values, size=len(pnl_values), replace=True)
            final_balance = self.initial_balance + sampled_pnl.sum()
            final_balances.append(final_balance)
        
        final_balances = np.array(final_balances)
        
        # Calculate statistics
        mean_final = final_balances.mean()
        std_final = final_balances.std()
        percentile_low = np.percentile(final_balances, (1 - confidence_level) * 100)
        percentile_high = np.percentile(final_balances, confidence_level * 100)
        
        # Probability of profit
        prob_profit = (final_balances > self.initial_balance).sum() / n_simulations
        
        return {
            'mean_final_balance': mean_final,
            'std_final_balance': std_final,
            'percentile_low': percentile_low,
            'percentile_high': percentile_high,
            'confidence_level': confidence_level,
            'probability_profit': prob_profit,
            'worst_case': final_balances.min(),
            'best_case': final_balances.max()
        }
    
    def _calculate_consistency(self, results: List[Dict]) -> Dict:
        """Calculate consistency metrics across walk-forward periods"""
        returns = [r['total_return_pct'] for r in results]
        sharpe_ratios = [r['sharpe_ratio'] for r in results]
        
        return {
            'return_std': np.std(returns),
            'return_cv': np.std(returns) / np.mean(returns) if np.mean(returns) != 0 else 0,
            'sharpe_std': np.std(sharpe_ratios),
            'positive_periods': sum(1 for r in returns if r > 0),
            'negative_periods': sum(1 for r in returns if r < 0)
        }
    
    def _calculate_pnl(self, position: Dict, current_price: float) -> float:
        """Calculate profit/loss for a position"""
        if position['type'] == 'BUY':
            pnl = (current_price - position['entry_price']) * position['volume'] * 100000
        else:
            pnl = (position['entry_price'] - current_price) * position['volume'] * 100000
        
        return pnl

