"""
Main Entry Point for Forex Algorithmic Trading System
"""
import logging
import time
import sys
from datetime import datetime

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.moving_average_crossover import MovingAverageCrossover
from strategies.rsi_strategy import RSIStrategy
from risk_manager import RiskManager
from trading_engine import TradingEngine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'trading_log_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main function"""
    logger.info("=" * 50)
    logger.info("Forex Algorithmic Trading System Starting...")
    logger.info("=" * 50)
    
    # Initialize broker
    broker = MT5Broker(Config.MT5_LOGIN, Config.MT5_PASSWORD, Config.MT5_SERVER)
    
    if not broker.connect():
        logger.error("Failed to connect to broker. Please check your credentials in .env file")
        return
    
    # Initialize strategy (you can change this to RSIStrategy or create your own)
    strategy = MovingAverageCrossover({
        'fast_period': 10,
        'slow_period': 30,
        'stop_loss_pips': 50,
        'take_profit_pips': 100
    })
    
    # Initialize risk manager
    account_info = broker.get_account_info()
    initial_balance = account_info['balance'] if account_info else Config.ACCOUNT_BALANCE
    
    risk_manager = RiskManager(
        account_balance=initial_balance,
        risk_per_trade=Config.RISK_PER_TRADE,
        max_positions=Config.MAX_POSITIONS,
        max_daily_loss=Config.MAX_DAILY_LOSS,
        max_drawdown=Config.MAX_DRAWDOWN
    )
    
    # Initialize trading engine
    engine = TradingEngine(broker, strategy, risk_manager)
    
    if not engine.start():
        logger.error("Failed to start trading engine")
        broker.disconnect()
        return
    
    logger.info(f"Trading Engine Started")
    logger.info(f"Strategy: {strategy.name}")
    logger.info(f"Trading Pairs: {', '.join(Config.TRADING_PAIRS)}")
    logger.info(f"Risk per Trade: {Config.RISK_PER_TRADE * 100}%")
    
    try:
        # Main trading loop
        cycle_count = 0
        while engine.running:
            cycle_count += 1
            logger.info(f"\n--- Trading Cycle #{cycle_count} ---")
            
            # Run trading cycle
            engine.run_cycle()
            
            # Get and display status
            status = engine.get_status()
            logger.info(f"Positions: {status['positions_count']}")
            logger.info(f"Balance: ${status['account_balance']:.2f}")
            logger.info(f"Equity: ${status['equity']:.2f}")
            logger.info(f"Profit: ${status['profit']:.2f}")
            
            # Wait before next cycle (adjust based on your timeframe)
            time.sleep(60)  # Wait 1 minute between cycles
    
    except KeyboardInterrupt:
        logger.info("\nShutting down trading engine...")
        engine.stop()
        broker.disconnect()
        logger.info("Trading system stopped")
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        engine.stop()
        broker.disconnect()

if __name__ == "__main__":
    main()

