"""
Main Trading Engine
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import time

from brokers.mt5_broker import MT5Broker
from strategies.base_strategy import BaseStrategy
from risk_manager import RiskManager
from config import Config

logger = logging.getLogger(__name__)

class TradingEngine:
    """Main trading engine that coordinates broker, strategy, and risk management"""
    
    def __init__(self, broker: MT5Broker, strategy: BaseStrategy, risk_manager: RiskManager):
        self.broker = broker
        self.strategy = strategy
        self.risk_manager = risk_manager
        self.running = False
        self.positions = {}
        
    def start(self):
        """Start the trading engine"""
        if not self.broker.connected:
            logger.error("Broker not connected")
            return False
        
        self.running = True
        logger.info(f"Trading engine started with strategy: {self.strategy.name}")
        return True
    
    def stop(self):
        """Stop the trading engine"""
        self.running = False
        logger.info("Trading engine stopped")
    
    def update_positions(self):
        """Update and manage existing positions"""
        all_positions = self.broker.get_positions()
        
        for pos in all_positions:
            ticket = pos['ticket']
            symbol = pos['symbol']
            
            # Get current market data
            data = self.broker.get_rates(symbol, Config.TIMEFRAMES['M15'], 100)
            if data is None:
                continue
            
            # Check if we should exit
            if self.strategy.should_exit(pos, data):
                logger.info(f"Strategy signals exit for position {ticket}")
                self.broker.close_position(ticket)
                if ticket in self.positions:
                    del self.positions[ticket]
            else:
                self.positions[ticket] = pos
    
    def check_entry_signals(self):
        """Check for new entry signals"""
        for symbol in Config.TRADING_PAIRS:
            # Get current positions for this symbol
            symbol_positions = [p for p in self.positions.values() if p['symbol'] == symbol]
            
            # Check if we can open new position
            if not self.risk_manager.can_open_position(len(symbol_positions)):
                continue
            
            # Get market data
            data = self.broker.get_rates(symbol, Config.TIMEFRAMES['M15'], 200)
            if data is None or len(data) < 50:
                continue
            
            # Check for entry signal
            signal = self.strategy.should_enter(data)
            if signal is None:
                continue
            
            # Get current price
            current_price = self.broker.get_current_price(symbol)
            if current_price is None:
                continue
            
            entry_price = current_price['ask'] if signal == 'BUY' else current_price['bid']
            
            # Calculate stop loss and take profit
            stop_loss = self.strategy.calculate_stop_loss(
                entry_price, signal, self.strategy.params.get('stop_loss_pips', 50)
            )
            take_profit = self.strategy.calculate_take_profit(
                entry_price, signal, self.strategy.params.get('take_profit_pips', 100)
            )
            
            # Calculate position size
            account_info = self.broker.get_account_info()
            if account_info:
                self.risk_manager.update_balance(account_info['balance'])
            
            lot_size = self.risk_manager.calculate_position_size(entry_price, stop_loss)
            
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
                logger.info(f"Opened {signal} position: {symbol} @ {entry_price}, SL: {stop_loss}, TP: {take_profit}")
                self.positions[ticket] = {
                    'ticket': ticket,
                    'symbol': symbol,
                    'type': signal,
                    'entry_price': entry_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'opened_at': datetime.now()
                }
    
    def run_cycle(self):
        """Run one trading cycle"""
        if not self.running:
            return
        
        try:
            # Update existing positions
            self.update_positions()
            
            # Check for new entry signals
            self.check_entry_signals()
            
            # Update account info
            account_info = self.broker.get_account_info()
            if account_info:
                self.risk_manager.update_balance(account_info['balance'])
                logger.info(f"Account Balance: ${account_info['balance']:.2f}, "
                          f"Equity: ${account_info['equity']:.2f}, "
                          f"Profit: ${account_info['profit']:.2f}")
        
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}", exc_info=True)
    
    def get_status(self) -> Dict:
        """Get current trading engine status"""
        account_info = self.broker.get_account_info() or {}
        risk_metrics = self.risk_manager.get_risk_metrics()
        
        return {
            'running': self.running,
            'strategy': self.strategy.name,
            'positions_count': len(self.positions),
            'account_balance': account_info.get('balance', 0),
            'equity': account_info.get('equity', 0),
            'profit': account_info.get('profit', 0),
            'risk_metrics': risk_metrics,
            'positions': list(self.positions.values())
        }

