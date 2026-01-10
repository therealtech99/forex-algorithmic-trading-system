"""
Backtesting Entry Point
"""
import logging
import sys
import pandas as pd
from datetime import datetime

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.moving_average_crossover import MovingAverageCrossover
from strategies.rsi_strategy import RSIStrategy
from backtester import Backtester

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_backtest():
    """Run backtest on historical data"""
    logger.info("=" * 50)
    logger.info("Forex Algorithmic Trading - Backtesting")
    logger.info("=" * 50)
    
    # Connect to broker to get historical data
    broker = MT5Broker(Config.MT5_LOGIN, Config.MT5_PASSWORD, Config.MT5_SERVER)
    
    if not broker.connect():
        logger.error("Failed to connect to broker")
        return
    
    # Initialize strategy
    strategy = MovingAverageCrossover({
        'fast_period': 10,
        'slow_period': 30,
        'stop_loss_pips': 50,
        'take_profit_pips': 100
    })
    
    # Get historical data
    symbol = Config.TRADING_PAIRS[0]  # Use first trading pair
    logger.info(f"Fetching historical data for {symbol}...")
    
    data = broker.get_rates(symbol, Config.TIMEFRAMES['H1'], 1000)
    if data is None:
        logger.error("Failed to get historical data")
        broker.disconnect()
        return
    
    logger.info(f"Loaded {len(data)} candles from {data.iloc[0]['time']} to {data.iloc[-1]['time']}")
    
    # Run backtest
    backtester = Backtester(strategy, initial_balance=Config.ACCOUNT_BALANCE,
                           risk_per_trade=Config.RISK_PER_TRADE)
    
    logger.info("Running backtest...")
    results = backtester.run(data, symbol)
    
    # Display results
    logger.info("\n" + "=" * 50)
    logger.info("BACKTEST RESULTS")
    logger.info("=" * 50)
    logger.info(f"Initial Balance: ${results['initial_balance']:.2f}")
    logger.info(f"Final Balance: ${results['final_balance']:.2f}")
    logger.info(f"Total Return: {results['total_return']:.2f}%")
    logger.info(f"Total Trades: {results['total_trades']}")
    logger.info(f"Winning Trades: {results['winning_trades']}")
    logger.info(f"Losing Trades: {results['losing_trades']}")
    logger.info(f"Win Rate: {results['win_rate']:.2f}%")
    logger.info(f"Average Win: ${results['avg_win']:.2f}")
    logger.info(f"Average Loss: ${results['avg_loss']:.2f}")
    logger.info(f"Profit Factor: {results['profit_factor']:.2f}")
    logger.info(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    logger.info(f"Max Drawdown: {results['max_drawdown']:.2f}%")
    logger.info("=" * 50)
    
    broker.disconnect()

if __name__ == "__main__":
    run_backtest()

