"""
Configuration settings for the Forex Algorithmic Trading System
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # MetaTrader5 Settings
    MT5_LOGIN = os.getenv('MT5_LOGIN', '')
    MT5_PASSWORD = os.getenv('MT5_PASSWORD', '')
    MT5_SERVER = os.getenv('MT5_SERVER', '')
    
    # OANDA Settings
    OANDA_ACCOUNT_ID = os.getenv('OANDA_ACCOUNT_ID', '')
    OANDA_API_KEY = os.getenv('OANDA_API_KEY', '')
    OANDA_ENVIRONMENT = os.getenv('OANDA_ENVIRONMENT', 'practice')
    
    # Trading Parameters
    ACCOUNT_BALANCE = float(os.getenv('ACCOUNT_BALANCE', '10000'))
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', '0.02'))  # 2% risk per trade
    MAX_POSITIONS = int(os.getenv('MAX_POSITIONS', '3'))
    DEFAULT_LOT_SIZE = float(os.getenv('DEFAULT_LOT_SIZE', '0.01'))
    
    # Trading Pairs
    TRADING_PAIRS = os.getenv('TRADING_PAIRS', 'EURUSD,GBPUSD,USDJPY,AUDUSD').split(',')
    
    # Telegram Notifications
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
    
    # Risk Management
    MAX_DAILY_LOSS = 0.05  # 5% max daily loss
    MAX_DRAWDOWN = 0.15  # 15% max drawdown
    STOP_LOSS_PIPS = 50
    TAKE_PROFIT_PIPS = 100
    
    # Timeframes
    TIMEFRAMES = {
        'M1': 1,
        'M5': 5,
        'M15': 15,
        'M30': 30,
        'H1': 60,
        'H4': 240,
        'D1': 1440
    }

