"""
Advanced Order Management
Trailing stops, partial exits, and advanced order types
"""
import logging
from typing import Dict, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)

class OrderManager:
    """
    Advanced order management with:
    - Trailing stops
    - Partial position exits
    - Break-even stops
    - Time-based exits
    """
    
    def __init__(self, broker):
        self.broker = broker
        self.trailing_stops = {}  # {ticket: trailing_stop_config}
        self.partial_exits = {}   # {ticket: partial_exit_config}
        
    def set_trailing_stop(self, ticket: int, trail_pips: float, 
                         activation_pips: float = 0, step_pips: float = 0):
        """
        Set trailing stop for a position
        trail_pips: Distance of stop from price
        activation_pips: Profit required before trailing activates
        step_pips: Minimum price movement before updating stop
        """
        self.trailing_stops[ticket] = {
            'trail_pips': trail_pips,
            'activation_pips': activation_pips,
            'step_pips': step_pips,
            'highest_profit': 0,
            'current_stop': None
        }
        logger.info(f"Trailing stop set for position {ticket}: {trail_pips} pips")
    
    def update_trailing_stops(self, positions: List[Dict]) -> List[Dict]:
        """
        Update trailing stops for all positions
        Returns list of positions that need stop updates
        """
        updates = []
        
        for position in positions:
            ticket = position.get('ticket')
            if ticket not in self.trailing_stops:
                continue
            
            config = self.trailing_stops[ticket]
            position_type = position.get('type', 'BUY')
            entry_price = position.get('price_open', position.get('entry_price'))
            current_price = position.get('price_current', position.get('current_price'))
            
            if not entry_price or not current_price:
                continue
            
            # Calculate current profit in pips
            if position_type == 'BUY':
                profit_pips = (current_price - entry_price) / 0.0001
            else:
                profit_pips = (entry_price - current_price) / 0.0001
            
            # Check if trailing should activate
            if profit_pips < config['activation_pips']:
                continue
            
            # Update highest profit
            if profit_pips > config['highest_profit']:
                config['highest_profit'] = profit_pips
                
                # Calculate new stop level
                if position_type == 'BUY':
                    new_stop = current_price - (config['trail_pips'] * 0.0001)
                else:
                    new_stop = current_price + (config['trail_pips'] * 0.0001)
                
                # Check if stop needs updating (considering step)
                current_stop = position.get('stop_loss', config['current_stop'])
                if current_stop is None:
                    config['current_stop'] = new_stop
                    updates.append({
                        'ticket': ticket,
                        'new_stop': new_stop,
                        'reason': 'trailing_stop'
                    })
                else:
                    # Check if movement exceeds step
                    if position_type == 'BUY':
                        stop_diff = new_stop - current_stop
                    else:
                        stop_diff = current_stop - new_stop
                    
                    if abs(stop_diff) >= (config['step_pips'] * 0.0001):
                        config['current_stop'] = new_stop
                        updates.append({
                            'ticket': ticket,
                            'new_stop': new_stop,
                            'reason': 'trailing_stop'
                        })
        
        return updates
    
    def set_break_even_stop(self, ticket: int, activation_pips: float):
        """
        Set break-even stop loss
        Moves stop to entry price once profit reaches activation_pips
        """
        if ticket not in self.trailing_stops:
            self.trailing_stops[ticket] = {}
        
        self.trailing_stops[ticket]['break_even_activation'] = activation_pips
        self.trailing_stops[ticket]['break_even_set'] = False
        logger.info(f"Break-even stop set for position {ticket}: activates at {activation_pips} pips")
    
    def check_break_even(self, position: Dict) -> Optional[float]:
        """Check if break-even stop should be activated"""
        ticket = position.get('ticket')
        if ticket not in self.trailing_stops:
            return None
        
        config = self.trailing_stops[ticket]
        if 'break_even_activation' not in config or config.get('break_even_set', False):
            return None
        
        position_type = position.get('type', 'BUY')
        entry_price = position.get('price_open', position.get('entry_price'))
        current_price = position.get('price_current', position.get('current_price'))
        
        if not entry_price or not current_price:
            return None
        
        # Calculate profit in pips
        if position_type == 'BUY':
            profit_pips = (current_price - entry_price) / 0.0001
        else:
            profit_pips = (entry_price - current_price) / 0.0001
        
        # Activate break-even
        if profit_pips >= config['break_even_activation']:
            config['break_even_set'] = True
            logger.info(f"Break-even stop activated for position {ticket}")
            return entry_price
        
        return None
    
    def set_partial_exit(self, ticket: int, exit_percentages: List[float], 
                        exit_levels: List[float]):
        """
        Set partial exit levels
        exit_percentages: List of percentages to exit (e.g., [0.5, 0.3] = 50%, then 30%)
        exit_levels: List of profit levels in pips to trigger exits
        """
        if len(exit_percentages) != len(exit_levels):
            logger.error("exit_percentages and exit_levels must have same length")
            return
        
        self.partial_exits[ticket] = {
            'percentages': exit_percentages,
            'levels': exit_levels,
            'exited': [False] * len(exit_percentages)
        }
        logger.info(f"Partial exits set for position {ticket}")
    
    def check_partial_exits(self, position: Dict) -> Optional[Dict]:
        """Check if partial exit should be executed"""
        ticket = position.get('ticket')
        if ticket not in self.partial_exits:
            return None
        
        config = self.partial_exits[ticket]
        position_type = position.get('type', 'BUY')
        entry_price = position.get('price_open', position.get('entry_price'))
        current_price = position.get('price_current', position.get('current_price'))
        volume = position.get('volume', 0)
        
        if not entry_price or not current_price or volume == 0:
            return None
        
        # Calculate profit in pips
        if position_type == 'BUY':
            profit_pips = (current_price - entry_price) / 0.0001
        else:
            profit_pips = (entry_price - current_price) / 0.0001
        
        # Check each exit level
        for i, (level, percentage, exited) in enumerate(zip(
            config['levels'], config['percentages'], config['exited']
        )):
            if not exited and profit_pips >= level:
                exit_volume = volume * percentage
                config['exited'][i] = True
                logger.info(f"Partial exit triggered for position {ticket}: {percentage*100}% at {level} pips")
                return {
                    'ticket': ticket,
                    'volume': exit_volume,
                    'percentage': percentage,
                    'level': level
                }
        
        return None
    
    def remove_trailing_stop(self, ticket: int):
        """Remove trailing stop configuration"""
        if ticket in self.trailing_stops:
            del self.trailing_stops[ticket]
            logger.info(f"Trailing stop removed for position {ticket}")
    
    def remove_partial_exits(self, ticket: int):
        """Remove partial exit configuration"""
        if ticket in self.partial_exits:
            del self.partial_exits[ticket]
            logger.info(f"Partial exits removed for position {ticket}")
    
    def cleanup_closed_position(self, ticket: int):
        """Clean up configurations for closed position"""
        self.remove_trailing_stop(ticket)
        self.remove_partial_exits(ticket)

