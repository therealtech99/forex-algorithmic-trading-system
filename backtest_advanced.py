"""
Advanced Backtesting Entry Point
Includes walk-forward optimization and Monte Carlo simulation
"""
import logging
import sys
import pandas as pd
from datetime import datetime

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy
from advanced_backtester import AdvancedBacktester

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_advanced_backtest():
    """Run advanced backtest with walk-forward optimization"""
    logger.info("=" * 60)
    logger.info("Advanced Forex Algorithmic Trading - Backtesting")
    logger.info("=" * 60)
    
    # Connect to broker to get historical data
    broker = MT5Broker(Config.MT5_LOGIN, Config.MT5_PASSWORD, Config.MT5_SERVER)
    
    if not broker.connect():
        logger.error("Failed to connect to broker")
        return
    
    # Get historical data
    symbol = Config.TRADING_PAIRS[0]  # Use first trading pair
    logger.info(f"Fetching historical data for {symbol}...")
    
    data = broker.get_rates(symbol, Config.TIMEFRAMES['H1'], 2000)
    if data is None:
        logger.error("Failed to get historical data")
        broker.disconnect()
        return
    
    logger.info(f"Loaded {len(data)} candles from {data.iloc[0]['time']} to {data.iloc[-1]['time']}")
    
    # Initialize backtester
    backtester = AdvancedBacktester(
        AdvancedMultiTimeframeStrategy,
        initial_balance=Config.ACCOUNT_BALANCE,
        risk_per_trade=Config.RISK_PER_TRADE
    )
    
    # Run standard backtest
    logger.info("\nRunning standard backtest...")
    results = backtester.run_backtest(data, symbol, {
        'adx_period': 14,
        'adx_threshold': 25,
        'bb_period': 20,
        'macd_fast': 12,
        'macd_slow': 26,
        'stop_loss_atr_mult': 2.0,
        'take_profit_atr_mult': 3.0
    })
    
    # Display results
    logger.info("\n" + "=" * 60)
    logger.info("BACKTEST RESULTS")
    logger.info("=" * 60)
    logger.info(f"Initial Balance: ${results['initial_balance']:.2f}")
    logger.info(f"Final Balance: ${results['final_balance']:.2f}")
    logger.info(f"Total Return: {results['total_return_pct']:.2f}%")
    logger.info(f"Total Trades: {results['total_trades']}")
    logger.info(f"Win Rate: {results['win_rate_pct']:.2f}%")
    logger.info(f"Profit Factor: {results['profit_factor']:.2f}")
    logger.info(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    logger.info(f"Max Drawdown: {results['max_drawdown_pct']:.2f}%")
    
    # Run walk-forward optimization
    logger.info("\n" + "=" * 60)
    logger.info("WALK-FORWARD OPTIMIZATION")
    logger.info("=" * 60)
    
    param_grid = {
        'adx_threshold': [20, 25, 30],
        'stop_loss_atr_mult': [1.5, 2.0, 2.5],
        'take_profit_atr_mult': [2.5, 3.0, 3.5]
    }
    
    wf_results = backtester.walk_forward_optimization(
        data, symbol, param_grid, train_ratio=0.7, n_periods=5
    )
    
    logger.info(f"Average Return: {wf_results['average_return']:.2f}%")
    logger.info(f"Average Sharpe: {wf_results['average_sharpe']:.2f}")
    logger.info(f"Average Drawdown: {wf_results['average_drawdown']:.2f}%")
    logger.info(f"Consistency - Positive Periods: {wf_results['consistency']['positive_periods']}")
    
    # Run Monte Carlo simulation
    if results.get('trades'):
        logger.info("\n" + "=" * 60)
        logger.info("MONTE CARLO SIMULATION")
        logger.info("=" * 60)
        
        mc_results = backtester.monte_carlo_simulation(
            results['trades'], n_simulations=1000, confidence_level=0.95
        )
        
        logger.info(f"Mean Final Balance: ${mc_results['mean_final_balance']:.2f}")
        logger.info(f"95% Confidence Interval: ${mc_results['percentile_low']:.2f} - ${mc_results['percentile_high']:.2f}")
        logger.info(f"Probability of Profit: {mc_results['probability_profit']*100:.2f}%")
        logger.info(f"Worst Case: ${mc_results['worst_case']:.2f}")
        logger.info(f"Best Case: ${mc_results['best_case']:.2f}")
    
    broker.disconnect()
    logger.info("\nBacktesting complete!")

if __name__ == "__main__":
    run_advanced_backtest()

