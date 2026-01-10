"""
Advanced Main Entry Point for Forex Algorithmic Trading System
Uses all advanced features
"""
import logging
import time
import sys
from datetime import datetime

from config import Config
from brokers.mt5_broker import MT5Broker
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy
from risk_manager import RiskManager
from advanced_trading_engine import AdvancedTradingEngine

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
    """Main function with advanced features"""
    logger.info("=" * 60)
    logger.info("Advanced Forex Algorithmic Trading System Starting...")
    logger.info("=" * 60)
    
    # Initialize broker
    broker = MT5Broker(Config.MT5_LOGIN, Config.MT5_PASSWORD, Config.MT5_SERVER)
    
    if not broker.connect():
        logger.error("Failed to connect to broker. Please check your credentials in .env file")
        return
    
    # Initialize advanced strategy
    strategy = AdvancedMultiTimeframeStrategy({
        'higher_tf_period': 60,      # H1 for trend
        'lower_tf_period': 15,        # M15 for entries
        'adx_period': 14,
        'adx_threshold': 25,
        'bb_period': 20,
        'bb_std': 2.0,
        'macd_fast': 12,
        'macd_slow': 26,
        'stoch_period': 14,
        'stop_loss_atr_mult': 2.0,
        'take_profit_atr_mult': 3.0,
        'use_trailing_stop': True,
        'trail_stop_pips': 30,
        'trail_activation_pips': 20,
        'use_break_even': True,
        'break_even_pips': 30
    })
    
    # Initialize advanced risk manager
    account_info = broker.get_account_info()
    initial_balance = account_info['balance'] if account_info else Config.ACCOUNT_BALANCE
    
    risk_manager = RiskManager(
        account_balance=initial_balance,
        risk_per_trade=Config.RISK_PER_TRADE,
        max_positions=Config.MAX_POSITIONS,
        max_daily_loss=Config.MAX_DAILY_LOSS,
        max_drawdown=Config.MAX_DRAWDOWN,
        use_kelly=True,              # Enable Kelly Criterion
        kelly_fraction=0.25,         # Use 25% of Kelly for safety
        volatility_lookback=20
    )
    
    # Initialize advanced trading engine
    engine = AdvancedTradingEngine(broker, strategy, risk_manager)
    
    if not engine.start():
        logger.error("Failed to start trading engine")
        broker.disconnect()
        return
    
    logger.info("Trading engine started successfully")
    logger.info("Press Ctrl+C to stop")
    
    try:
        while engine.running:
            engine.run_cycle()
            
            # Print status every 10 cycles
            if hasattr(engine, '_cycle_count'):
                engine._cycle_count += 1
            else:
                engine._cycle_count = 1
            
            if engine._cycle_count % 10 == 0:
                status = engine.get_status()
                logger.info(f"Status - Positions: {status['positions_count']}, "
                          f"Balance: ${status['account_balance']:.2f}, "
                          f"Equity: ${status['equity']:.2f}")
            
            time.sleep(1)  # Wait 1 second between cycles
    
    except KeyboardInterrupt:
        logger.info("Stopping trading engine...")
        engine.stop()
        
        # Print final performance report
        logger.info("\n" + engine.get_performance_report())
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        engine.stop()
    
    finally:
        broker.disconnect()
        logger.info("System shutdown complete")

if __name__ == "__main__":
    main()

