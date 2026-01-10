"""
Advanced Trading Engine
Integrates all advanced features: order management, portfolio optimization, performance analytics
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import time
import pandas as pd

from brokers.mt5_broker import MT5Broker
from strategies.base_strategy import BaseStrategy
from risk_manager import RiskManager
from config import Config
from utils.order_manager import OrderManager
from utils.performance_analytics import PerformanceAnalytics
from utils.portfolio_optimizer import PortfolioOptimizer
from utils.indicators import calculate_atr

logger = logging.getLogger(__name__)

class AdvancedTradingEngine:
    """
    Advanced trading engine with:
    - Trailing stops and partial exits
    - Portfolio optimization
    - Performance analytics
    - Multi-timeframe analysis
    - Advanced risk management
    """
    
    def __init__(self, broker: MT5Broker, strategy: BaseStrategy, risk_manager: RiskManager):
        self.broker = broker
        self.strategy = strategy
        self.risk_manager = risk_manager
        self.running = False
        self.positions = {}
        
        # Advanced features
        self.order_manager = OrderManager(broker)
        self.performance_analytics = PerformanceAnalytics()
        self.portfolio_optimizer = PortfolioOptimizer()
        
        # Multi-timeframe data cache
        self.multi_tf_data = {}
        
    def start(self):
        """Start the trading engine"""
        if not self.broker.connected:
            logger.error("Broker not connected")
            return False
        
        self.running = True
        logger.info(f"Advanced trading engine started with strategy: {self.strategy.name}")
        
        # Initialize portfolio optimizer with historical data
        self._initialize_portfolio_optimizer()
        
        return True
    
    def stop(self):
        """Stop the trading engine"""
        self.running = False
        logger.info("Advanced trading engine stopped")
    
    def _initialize_portfolio_optimizer(self):
        """Initialize portfolio optimizer with historical returns"""
        price_data = {}
        for symbol in Config.TRADING_PAIRS:
            data = self.broker.get_rates(symbol, Config.TIMEFRAMES['H1'], 500)
            if data is not None:
                price_data[symbol] = data
        
        if price_data:
            returns = self.portfolio_optimizer.calculate_returns(price_data)
            self.portfolio_optimizer.calculate_covariance_matrix(returns)
            self.portfolio_optimizer.calculate_expected_returns(returns)
            
            # Update correlation matrix in risk manager
            self.risk_manager.update_correlation_matrix(
                list(price_data.keys()), price_data
            )
    
    def update_positions(self):
        """Update and manage existing positions with advanced features"""
        all_positions = self.broker.get_positions()
        
        for pos in all_positions:
            ticket = pos['ticket']
            symbol = pos['symbol']
            
            # Get current market data
            data = self.broker.get_rates(symbol, Config.TIMEFRAMES['M15'], 100)
            if data is None:
                continue
            
            # Check break-even stops
            break_even_stop = self.order_manager.check_break_even(pos)
            if break_even_stop:
                logger.info(f"Moving stop to break-even for position {ticket}")
                # Note: MT5 broker would need modify_position method for this
                # For now, we log it
            
            # Check partial exits
            partial_exit = self.order_manager.check_partial_exits(pos)
            if partial_exit:
                logger.info(f"Partial exit triggered for position {ticket}: "
                          f"{partial_exit['percentage']*100}%")
                # Note: Would need broker method to partially close position
            
            # Update trailing stops
            stop_updates = self.order_manager.update_trailing_stops([pos])
            for update in stop_updates:
                if update['ticket'] == ticket:
                    logger.info(f"Updating trailing stop for position {ticket}: "
                              f"{update['new_stop']}")
                    # Note: Would need broker method to modify stop loss
            
            # Check if strategy signals exit
            if self.strategy.should_exit(pos, data):
                logger.info(f"Strategy signals exit for position {ticket}")
                self.broker.close_position(ticket)
                self.order_manager.cleanup_closed_position(ticket)
                if ticket in self.positions:
                    # Record trade for analytics
                    closed_pos = self.positions[ticket]
                    trade = {
                        'entry_time': closed_pos.get('opened_at', datetime.now()),
                        'exit_time': datetime.now(),
                        'symbol': symbol,
                        'type': pos['type'],
                        'entry_price': closed_pos.get('entry_price', pos['price_open']),
                        'exit_price': pos['price_current'],
                        'volume': pos['volume'],
                        'pnl': pos['profit'],
                        'return_pct': (pos['profit'] / (pos['volume'] * 100000 * pos['price_open'] * 0.0001)) * 100
                    }
                    self.performance_analytics.record_trade(trade)
                    self.risk_manager.record_trade(trade)
                    del self.positions[ticket]
            else:
                self.positions[ticket] = pos
    
    def check_entry_signals(self):
        """Check for new entry signals with advanced features"""
        for symbol in Config.TRADING_PAIRS:
            # Get current positions for this symbol
            symbol_positions = [p for p in self.positions.values() if p['symbol'] == symbol]
            
            # Check if we can open new position (with correlation check)
            if not self.risk_manager.can_open_position(
                len(symbol_positions),
                new_symbol=symbol,
                existing_positions=list(self.positions.values())
            ):
                continue
            
            # Ensure symbol is enabled in MT5 before getting rates
            try:
                import MetaTrader5 as mt5
                symbol_info = mt5.symbol_info(symbol)
                if symbol_info:
                    if not symbol_info.visible:
                        mt5.symbol_select(symbol, True)
                else:
                    # Symbol not found, skip this symbol
                    continue
            except:
                pass  # Continue even if selection fails
            
            # Get market data for multiple timeframes
            lower_tf_data = self.broker.get_rates(symbol, Config.TIMEFRAMES['M15'], 200)
            higher_tf_data = self.broker.get_rates(symbol, Config.TIMEFRAMES['H1'], 200)
            
            if lower_tf_data is None or len(lower_tf_data) < 50:
                continue
            
            # Check for entry signal (with multi-timeframe support)
            if hasattr(self.strategy, 'should_enter') and higher_tf_data is not None:
                signal = self.strategy.should_enter(lower_tf_data, higher_tf_data)
            else:
                signal = self.strategy.should_enter(lower_tf_data)
            
            if signal is None:
                continue
            
            # Get current price
            current_price = self.broker.get_current_price(symbol)
            if current_price is None:
                continue
            
            entry_price = current_price['ask'] if signal == 'BUY' else current_price['bid']
            
            # Calculate ATR for dynamic stop loss
            atr = calculate_atr(lower_tf_data, period=14)
            current_atr = atr.iloc[-1] if len(atr) > 0 and not pd.isna(atr.iloc[-1]) else None
            
            # Calculate stop loss and take profit
            if hasattr(self.strategy, 'calculate_stop_loss') and current_atr is not None:
                stop_loss = self.strategy.calculate_stop_loss(
                    entry_price, signal, atr=current_atr,
                    atr_multiplier=self.strategy.params.get('stop_loss_atr_mult', 2.0)
                )
                take_profit = self.strategy.calculate_take_profit(
                    entry_price, signal, atr=current_atr,
                    atr_multiplier=self.strategy.params.get('take_profit_atr_mult', 3.0)
                )
            else:
                stop_loss = self.strategy.calculate_stop_loss(
                    entry_price, signal, self.strategy.params.get('stop_loss_pips', 50)
                )
                take_profit = self.strategy.calculate_take_profit(
                    entry_price, signal, self.strategy.params.get('take_profit_pips', 100)
                )
            
            # Calculate position size with advanced methods
            account_info = self.broker.get_account_info()
            if account_info:
                self.risk_manager.update_balance(account_info['balance'])
            
            # Get trade statistics for Kelly Criterion
            trade_stats = self.risk_manager.get_trade_statistics()
            
            # Get volatility for volatility-based sizing
            volatility = current_atr / entry_price if current_atr else None
            
            lot_size = self.risk_manager.calculate_position_size(
                entry_price, stop_loss,
                volatility=volatility,
                win_rate=trade_stats.get('win_rate'),
                avg_win=trade_stats.get('avg_win'),
                avg_loss=trade_stats.get('avg_loss')
            )
            
            # Place order
            ticket = self.broker.place_order(
                symbol=symbol,
                order_type=signal,
                volume=lot_size,
                price=entry_price,
                sl=stop_loss,
                tp=take_profit,
                comment=f"{self.strategy.name}"
            )
            
            if ticket:
                logger.info(f"Opened {signal} position: {symbol} @ {entry_price}, "
                          f"SL: {stop_loss}, TP: {take_profit}, Size: {lot_size} lots")
                
                position_data = {
                    'ticket': ticket,
                    'symbol': symbol,
                    'type': signal,
                    'entry_price': entry_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'opened_at': datetime.now(),
                    'volume': lot_size
                }
                self.positions[ticket] = position_data
                
                # Set trailing stop if configured
                if self.strategy.params.get('use_trailing_stop', False):
                    trail_pips = self.strategy.params.get('trail_stop_pips', 30)
                    activation_pips = self.strategy.params.get('trail_activation_pips', 20)
                    self.order_manager.set_trailing_stop(
                        ticket, trail_pips, activation_pips
                    )
                
                # Set break-even stop if configured
                if self.strategy.params.get('use_break_even', False):
                    activation_pips = self.strategy.params.get('break_even_pips', 30)
                    self.order_manager.set_break_even_stop(ticket, activation_pips)
    
    def run_cycle(self):
        """Run one trading cycle"""
        if not self.running:
            return
        
        try:
            # Update existing positions
            self.update_positions()
            
            # Check for new entry signals
            self.check_entry_signals()
            
            # Update account info and record equity
            account_info = self.broker.get_account_info()
            if account_info:
                self.risk_manager.update_balance(account_info['balance'])
                self.performance_analytics.record_equity(
                    datetime.now(), account_info['equity']
                )
                
                logger.info(f"Account Balance: ${account_info['balance']:.2f}, "
                          f"Equity: ${account_info['equity']:.2f}, "
                          f"Profit: ${account_info['profit']:.2f}")
        
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}", exc_info=True)
    
    def get_status(self) -> Dict:
        """Get current trading engine status with advanced metrics"""
        account_info = self.broker.get_account_info() or {}
        risk_metrics = self.risk_manager.get_risk_metrics()
        
        # Calculate portfolio risk
        portfolio_risk = self.risk_manager.calculate_portfolio_risk(
            list(self.positions.values()),
            self.risk_manager.correlation_matrix
        )
        
        # Get performance metrics
        initial_balance = risk_metrics.get('account_balance', account_info.get('balance', 0))
        perf_metrics = self.performance_analytics.calculate_metrics(initial_balance)
        
        return {
            'running': self.running,
            'strategy': self.strategy.name,
            'positions_count': len(self.positions),
            'account_balance': account_info.get('balance', 0),
            'equity': account_info.get('equity', 0),
            'profit': account_info.get('profit', 0),
            'risk_metrics': risk_metrics,
            'portfolio_risk': portfolio_risk,
            'performance_metrics': perf_metrics,
            'positions': list(self.positions.values())
        }
    
    def get_performance_report(self) -> str:
        """Get formatted performance report"""
        account_info = self.broker.get_account_info() or {}
        initial_balance = account_info.get('balance', 10000)
        return self.performance_analytics.generate_report(initial_balance)

