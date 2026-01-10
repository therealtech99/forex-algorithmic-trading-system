"""
MetaTrader5 Broker Integration
"""
import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
import os
import platform

logger = logging.getLogger(__name__)

class MT5Broker:
    """MetaTrader5 broker connection and trading operations"""
    
    def __init__(self, login: str, password: str, server: str, path: str = None):
        self.login = login
        self.password = password
        self.server = server
        self.path = path
        self.connected = False
        
    def _find_mt5_path(self) -> Optional[str]:
        """Try to find MT5 installation path"""
        system = platform.system()
        
        if system == "Windows":
            # Common MT5 installation paths on Windows
            possible_paths = [
                r"C:\Program Files\MetaTrader 5\terminal64.exe",
                r"C:\Program Files (x86)\MetaTrader 5\terminal64.exe",
                r"C:\Users\{}\AppData\Roaming\MetaQuotes\Terminal\*\terminal64.exe".format(os.getenv('USERNAME', '')),
                r"D:\Program Files\MetaTrader 5\terminal64.exe",
                r"D:\Program Files (x86)\MetaTrader 5\terminal64.exe",
            ]
            
            # Check registry or environment variables
            for path_template in possible_paths:
                if '*' in path_template:
                    # Handle wildcard paths
                    import glob
                    matches = glob.glob(path_template)
                    if matches:
                        return os.path.dirname(matches[0])
                else:
                    if os.path.exists(path_template):
                        return os.path.dirname(path_template)
        
        return None
        
    def connect(self) -> bool:
        """Initialize and connect to MT5"""
        # Try to initialize MT5
        mt5_path = self.path
        if not mt5_path:
            # Try to find MT5 path automatically
            mt5_path = self._find_mt5_path()
        
        # Initialize with or without path
        if mt5_path:
            logger.info(f"Attempting to initialize MT5 from path: {mt5_path}")
            if not mt5.initialize(path=mt5_path):
                error = mt5.last_error()
                logger.error(f"MT5 initialization failed with path {mt5_path}: {error}")
                # Try without path as fallback
                logger.info("Retrying initialization without path...")
                if not mt5.initialize():
                    error = mt5.last_error()
                    logger.error(f"MT5 initialization failed: {error}")
                    return False
        else:
            logger.info("Attempting to initialize MT5 (auto-detect path)...")
            if not mt5.initialize():
                error = mt5.last_error()
                logger.error(f"MT5 initialization failed: {error}")
                # Provide helpful error message
                if "file not found" in str(error).lower() or "cannot find" in str(error).lower():
                    logger.error("MT5 terminal not found. Please ensure MetaTrader 5 is installed.")
                    logger.error("Common installation paths:")
                    logger.error("  - C:\\Program Files\\MetaTrader 5")
                    logger.error("  - C:\\Program Files (x86)\\MetaTrader 5")
                return False
        
        # Get terminal info
        terminal_info = mt5.terminal_info()
        if terminal_info:
            logger.info(f"MT5 Terminal: {terminal_info.name} {terminal_info.build}")
            logger.info(f"Terminal Path: {terminal_info.path}")
            
        # Attempt login
        logger.info(f"Attempting to login: Login={self.login}, Server={self.server}")
        
        # Convert login to integer if it's a string
        login_int = int(self.login) if isinstance(self.login, str) and self.login.isdigit() else self.login
        
        authorized = mt5.login(login_int, password=self.password, server=self.server)
        if not authorized:
            error = mt5.last_error()
            logger.error(f"MT5 login failed: {error}")
            logger.error(f"Login: {self.login}, Server: {self.server}")
            logger.error("Please verify:")
            logger.error("  1. Login credentials are correct")
            logger.error("  2. Server name matches exactly (case-sensitive)")
            logger.error("  3. MT5 terminal is running and logged in to the same account")
            logger.error("  4. Account is enabled for algorithmic trading")
            mt5.shutdown()
            return False
            
        self.connected = True
        account_info = mt5.account_info()
        if account_info:
            logger.info(f"Successfully connected to MT5!")
            logger.info(f"  Account: {account_info.login}")
            logger.info(f"  Balance: {account_info.balance}")
            logger.info(f"  Equity: {account_info.equity}")
            logger.info(f"  Server: {account_info.server}")
            logger.info(f"  Company: {account_info.company}")
        return True
    
    def disconnect(self):
        """Disconnect from MT5"""
        mt5.shutdown()
        self.connected = False
        logger.info("Disconnected from MT5")
    
    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        if not self.connected:
            return None
            
        account_info = mt5.account_info()
        if account_info:
            return {
                'balance': account_info.balance,
                'equity': account_info.equity,
                'margin': account_info.margin,
                'free_margin': account_info.margin_free,
                'margin_level': account_info.margin_level,
                'profit': account_info.profit,
                'currency': account_info.currency
            }
        return None
    
    def get_rates(self, symbol: str, timeframe: int, count: int = 1000) -> Optional[pd.DataFrame]:
        """Get historical rates for a symbol with improved error handling"""
        if not self.connected:
            logger.warning(f"Not connected to MT5, cannot get rates for {symbol}")
            return None
        
        try:
            # Ensure symbol exists and is selected
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                # Try alternative symbol names (e.g., EURUSD.m, EURUSD.)
                alternatives = [symbol + '.m', symbol + '.', symbol + 'c', symbol + 'M']
                for alt_symbol in alternatives:
                    alt_info = mt5.symbol_info(alt_symbol)
                    if alt_info:
                        symbol = alt_symbol
                        symbol_info = alt_info
                        logger.info(f"Using alternative symbol name: {alt_symbol}")
                        break
                
                if symbol_info is None:
                    # Only log error once per symbol to avoid spam
                    if not hasattr(self, '_symbol_error_logged'):
                        self._symbol_error_logged = set()
                    if symbol not in self._symbol_error_logged:
                        logger.warning(f"Symbol {symbol} not found. Please enable it in MT5 Market Watch.")
                        self._symbol_error_logged.add(symbol)
                    return None
            
            # Select symbol if not visible
            if not symbol_info.visible:
                if not mt5.symbol_select(symbol, True):
                    if not hasattr(self, '_symbol_select_error_logged'):
                        self._symbol_select_error_logged = set()
                    if symbol not in self._symbol_select_error_logged:
                        logger.warning(f"Failed to select symbol {symbol}. Please enable it manually in MT5 Market Watch.")
                        self._symbol_select_error_logged.add(symbol)
                    return None
            
            # Try multiple methods to get rates
            rates = None
            
            # Method 1: copy_rates_from_pos (from current position)
            try:
                rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            except Exception as e:
                logger.debug(f"copy_rates_from_pos failed for {symbol}: {e}")
            
            # Method 2: copy_rates_from (from specific date)
            if rates is None or len(rates) == 0:
                try:
                    from datetime import datetime, timedelta
                    date_from = datetime.now() - timedelta(days=30)  # Get last 30 days
                    rates = mt5.copy_rates_from(symbol, timeframe, date_from, count)
                except Exception as e:
                    logger.debug(f"copy_rates_from failed for {symbol}: {e}")
            
            # Method 3: copy_rates_range (date range)
            if rates is None or len(rates) == 0:
                try:
                    from datetime import datetime, timedelta
                    date_to = datetime.now()
                    date_from = date_to - timedelta(days=30)
                    rates = mt5.copy_rates_range(symbol, timeframe, date_from, date_to)
                except Exception as e:
                    logger.debug(f"copy_rates_range failed for {symbol}: {e}")
            
            # Check if we got valid rates
            if rates is None or len(rates) == 0:
                error = mt5.last_error()
                logger.error(f"Failed to get rates for {symbol}: {error}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(rates)
            if len(df) == 0:
                logger.warning(f"No rates data returned for {symbol}")
                return None
            
            # Convert time column
            if 'time' in df.columns:
                df['time'] = pd.to_datetime(df['time'], unit='s')
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting rates for {symbol}: {e}", exc_info=True)
            return None
    
    def get_current_price(self, symbol: str) -> Optional[Dict]:
        """Get current bid/ask price"""
        if not self.connected:
            return None
            
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            logger.error(f"Failed to get tick for {symbol}: {mt5.last_error()}")
            return None
            
        return {
            'bid': tick.bid,
            'ask': tick.ask,
            'spread': tick.ask - tick.bid,
            'time': datetime.fromtimestamp(tick.time)
        }
    
    def place_order(self, symbol: str, order_type: str, volume: float, 
                   price: float = None, sl: float = None, tp: float = None,
                   comment: str = "Algo Trade") -> Tuple[Optional[int], Optional[str]]:
        """
        Place an order
        order_type: 'BUY' or 'SELL'
        Returns: (order_id or None, error_message or None)
        """
        if not self.connected:
            error_msg = "Not connected to MT5. Please ensure MT5 terminal is running and connected."
            logger.error(error_msg)
            return None, error_msg
        
        # Check if MT5 is still connected
        if not mt5.terminal_info():
            error_msg = "MT5 terminal connection lost. Please restart MT5 terminal and reconnect."
            logger.error(error_msg)
            self.connected = False
            return None, error_msg
        
        try:
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                # Try to find similar symbols
                similar_symbols = self._find_similar_symbols(symbol)
                if similar_symbols:
                    error_msg = (f"Symbol '{symbol}' not found.\n\n"
                               f"Did you mean one of these?\n" + 
                               "\n".join([f"  • {s}" for s in similar_symbols[:5]]) +
                               f"\n\nOr check the SYMBOLS tab for all available symbols.")
                else:
                    error_msg = (f"Symbol '{symbol}' not found.\n\n"
                               f"Please check:\n"
                               f"1. Symbol name is correct (case-sensitive)\n"
                               f"2. Symbol is available in your MT5 account\n"
                               f"3. Symbol is enabled in MT5 Market Watch\n\n"
                               f"Go to SYMBOLS tab to see all available symbols.")
                logger.error(error_msg)
                return None, error_msg
            
            # Try to select/enable symbol if not visible
            if not symbol_info.visible:
                logger.info(f"Symbol {symbol} exists but not visible, attempting to select...")
                if not mt5.symbol_select(symbol, True):
                    # Try alternative symbol names
                    alternatives = self._try_alternative_names(symbol)
                    if alternatives:
                        error_msg = (f"Symbol '{symbol}' not available.\n\n"
                                   f"Try these alternatives:\n" +
                                   "\n".join([f"  • {alt}" for alt in alternatives[:3]]) +
                                   f"\n\nOr enable '{symbol}' in MT5 Market Watch first.")
                    else:
                        error_msg = (f"Symbol '{symbol}' is not available for trading.\n\n"
                                   f"Please:\n"
                                   f"1. Enable '{symbol}' in MT5 Market Watch (right-click → Show)\n"
                                   f"2. Check if your account allows trading this symbol\n"
                                   f"3. Verify symbol name in SYMBOLS tab")
                    logger.error(error_msg)
                    return None, error_msg
                logger.info(f"Symbol {symbol} successfully selected/enabled")
            
            point = symbol_info.point
            digits = symbol_info.digits
            
            # Normalize volume to symbol's volume step
            volume_step = symbol_info.volume_step
            volume = round(volume / volume_step) * volume_step
            volume = max(symbol_info.volume_min, min(symbol_info.volume_max, volume))
            
            if order_type == 'BUY':
                order_type_mt5 = mt5.ORDER_TYPE_BUY
                tick = mt5.symbol_info_tick(symbol)
                if tick is None:
                    error_msg = f"Failed to get current price for {symbol}"
                    logger.error(error_msg)
                    return None, error_msg
                if price is None:
                    price = tick.ask
            elif order_type == 'SELL':
                order_type_mt5 = mt5.ORDER_TYPE_SELL
                tick = mt5.symbol_info_tick(symbol)
                if tick is None:
                    error_msg = f"Failed to get current price for {symbol}"
                    logger.error(error_msg)
                    return None, error_msg
                if price is None:
                    price = tick.bid
            else:
                error_msg = f"Invalid order type: {order_type}. Must be 'BUY' or 'SELL'"
                logger.error(error_msg)
                return None, error_msg
            
            # Normalize SL/TP to symbol's point
            if sl is not None:
                sl = round(sl / point) * point
            if tp is not None:
                tp = round(tp / point) * point
            
            # Try different filling types
            filling_types = [mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_RETURN]
            filling_type = None
            for ft in filling_types:
                if symbol_info.trade_mode & ft:
                    filling_type = ft
                    break
            
            if filling_type is None:
                filling_type = mt5.ORDER_FILLING_IOC
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type_mt5,
                "price": price,
                "sl": sl if sl else 0,
                "tp": tp if tp else 0,
                "deviation": 20,
                "magic": 234000,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": filling_type,
            }
            
            result = mt5.order_send(request)
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                error_msg = f"Order failed: {result.comment or 'Unknown error'} (Code: {result.retcode})"
                logger.error(error_msg)
                return None, error_msg
            
            logger.info(f"Order placed successfully: {result.order}")
            return result.order, None
        except Exception as e:
            error_msg = f"Error placing order: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return None, error_msg
    
    def close_position(self, ticket: int) -> Tuple[bool, Optional[str]]:
        """Close a position by ticket
        Returns: (success: bool, error_message: Optional[str])
        """
        if not self.connected:
            error_msg = "Not connected to MT5. Please ensure MT5 terminal is running and connected."
            logger.error(error_msg)
            return False, error_msg
        
        # Check if MT5 is still connected
        if not mt5.terminal_info():
            error_msg = "MT5 terminal connection lost. Please restart MT5 terminal and reconnect."
            logger.error(error_msg)
            self.connected = False
            return False, error_msg
        
        try:
            position = mt5.positions_get(ticket=ticket)
            if position is None or len(position) == 0:
                error_msg = f"Position #{ticket} not found. It may have already been closed."
                logger.error(error_msg)
                return False, error_msg
            
            pos = position[0]
            symbol = pos.symbol
            volume = pos.volume
            
            # Get symbol info for filling type
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                error_msg = f"Symbol {symbol} information not available"
                logger.error(error_msg)
                return False, error_msg
            
            order_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
            
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                error_msg = f"Failed to get current price for {symbol}"
                logger.error(error_msg)
                return False, error_msg
            
            price = tick.bid if order_type == mt5.ORDER_TYPE_SELL else tick.ask
            
            # Try different filling types
            filling_types = [mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_RETURN]
            filling_type = None
            for ft in filling_types:
                if symbol_info.trade_mode & ft:
                    filling_type = ft
                    break
            
            if filling_type is None:
                filling_type = mt5.ORDER_FILLING_IOC
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 234000,
                "comment": "Close Position",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": filling_type,
            }
            
            result = mt5.order_send(request)
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                error_msg = f"Failed to close position: {result.comment or 'Unknown error'} (Code: {result.retcode})"
                logger.error(error_msg)
                return False, error_msg
            
            logger.info(f"Position {ticket} closed successfully")
            return True, None
        except Exception as e:
            error_msg = f"Error closing position: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg
    
    def get_positions(self, symbol: str = None) -> List[Dict]:
        """Get all open positions"""
        if not self.connected:
            return []
        
        if symbol:
            positions = mt5.positions_get(symbol=symbol)
        else:
            positions = mt5.positions_get()
        
        if positions is None:
            return []
        
        result = []
        for pos in positions:
            result.append({
                'ticket': pos.ticket,
                'symbol': pos.symbol,
                'type': 'BUY' if pos.type == mt5.ORDER_TYPE_BUY else 'SELL',
                'volume': pos.volume,
                'price_open': pos.price_open,
                'price_current': pos.price_current,
                'profit': pos.profit,
                'swap': pos.swap,
                'comment': pos.comment,
                'time': datetime.fromtimestamp(pos.time)
            })
        
        return result
    
    def get_all_symbols(self) -> List[str]:
        """Get all available symbols from MT5"""
        if not self.connected:
            return []
        
        try:
            symbols = mt5.symbols_get()
            if symbols is None:
                logger.error(f"Failed to get symbols: {mt5.last_error()}")
                return []
            
            # Return all symbols (visible or not)
            symbol_list = []
            for symbol in symbols:
                symbol_list.append(symbol.name)
            
            return sorted(symbol_list)
        except Exception as e:
            logger.error(f"Error getting symbols: {e}")
            return []
    
    def get_forex_symbols(self) -> List[str]:
        """Get only forex symbols"""
        all_symbols = self.get_all_symbols()
        if not all_symbols:
            return []
        
        # Filter for common forex patterns
        forex_symbols = []
        forex_keywords = ['EUR', 'USD', 'GBP', 'JPY', 'AUD', 'NZD', 'CAD', 'CHF', 
                         'XAU', 'XAG', 'GOLD', 'SILVER', 'BTC', 'ETH']
        
        for symbol in all_symbols:
            # Check if symbol contains forex keywords
            symbol_upper = symbol.upper()
            if any(keyword in symbol_upper for keyword in forex_keywords):
                # Additional check: should be tradeable
                symbol_info = mt5.symbol_info(symbol)
                if symbol_info:
                    forex_symbols.append(symbol)
        
        return sorted(forex_symbols) if forex_symbols else all_symbols[:100]  # Return first 100 if no filter match
    
    def _find_similar_symbols(self, symbol: str) -> List[str]:
        """Find similar symbol names"""
        try:
            all_symbols = self.get_all_symbols()
            if not all_symbols:
                return []
            
            symbol_upper = symbol.upper()
            similar = []
            
            # Exact match with different case
            for s in all_symbols:
                if s.upper() == symbol_upper and s != symbol:
                    similar.append(s)
            
            # Contains the symbol
            for s in all_symbols:
                if symbol_upper in s.upper() or s.upper() in symbol_upper:
                    if s not in similar:
                        similar.append(s)
            
            # Common alternatives for gold
            gold_alternatives = ['GOLD', 'XAU', 'XAU/USD', 'XAUUSD.m', 'XAUUSD.']
            if 'XAU' in symbol_upper or 'GOLD' in symbol_upper:
                for alt in gold_alternatives:
                    for s in all_symbols:
                        if alt in s.upper() and s not in similar:
                            similar.append(s)
            
            return similar[:10]  # Return top 10 matches
        except:
            return []
    
    def _try_alternative_names(self, symbol: str) -> List[str]:
        """Try common alternative symbol name formats"""
        alternatives = []
        symbol_upper = symbol.upper()
        
        # Common variations
        variations = [
            symbol_upper,
            symbol_upper.replace('USD', '/USD'),
            symbol_upper.replace('/', ''),
            symbol_upper + '.m',
            symbol_upper + '.c',
        ]
        
        # Gold specific
        if 'XAU' in symbol_upper:
            variations.extend(['GOLD', 'XAU/USD', 'XAUUSD.m'])
        elif 'GOLD' in symbol_upper:
            variations.extend(['XAUUSD', 'XAU/USD'])
        
        # Check which ones exist
        existing = []
        for alt in variations:
            if alt != symbol:
                symbol_info = mt5.symbol_info(alt)
                if symbol_info:
                    existing.append(alt)
        
        return existing

