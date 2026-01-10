# Trading GUI - Quick Start Guide

## 🚀 Launching the Application

### Method 1: Desktop Shortcut (Recommended)
1. Look for **"Forex Trading System"** icon on your desktop
2. Double-click to launch

### Method 2: Batch File
1. Double-click **"Forex_Trading_System.bat"** in the project folder

### Method 3: Command Line
```bash
python trading_gui.py
```

## 📋 Using the GUI

### Step 1: Connect to Broker
1. Enter your MT5 credentials:
   - **MT5 Login**: Your account number
   - **Password**: Your MT5 password
   - **Server**: Your broker's server name
2. Click **"Connect"** button
3. Wait for "Status: Connected" (green)

### Step 2: Select Strategy
1. Choose a strategy from the dropdown:
   - **Advanced Multi-Timeframe** (Recommended)
   - **Moving Average Crossover**
   - **RSI Strategy**

### Step 3: Configure Parameters
1. Adjust strategy parameters using the sliders
2. Watch the values update in real-time
3. Click **"Apply Parameters"** to save changes

### Step 4: Start Trading
1. Click **"▶ Start Trading"** button
2. Monitor positions and account info in real-time
3. View logs in the bottom-right panel

### Step 5: Stop Trading
1. Click **"⏹ Stop Trading"** when you want to stop
2. All positions remain open (managed by broker)

## 🛠️ Editing Strategies

### Quick Edit
1. Click **"📝 Edit Strategy File"** button
2. Strategy file opens in your default editor
3. Make changes and save
4. Restart trading to apply changes

### Manual Edit
1. Go to **File → Open Strategy File**
2. Or navigate to `strategies/` folder
3. Edit the strategy Python file
4. Save and restart trading

## 📊 Features

### Real-Time Monitoring
- **Account Information**: Balance, equity, margin, profit
- **Open Positions**: All active trades with details
- **Trading Logs**: Real-time system logs

### Strategy Configuration
- **Visual Sliders**: Easy parameter adjustment
- **Real-Time Values**: See parameter values as you adjust
- **Multiple Strategies**: Switch between strategies easily

### Menu Options
- **File → Open Strategy File**: Edit current strategy
- **File → Open Config File**: Edit configuration
- **Tools → View Performance Report**: See trading statistics
- **Tools → Export Logs**: Save logs to file
- **Tools → Open Strategies Folder**: Access all strategy files

## ⚙️ Strategy Parameters Guide

### Advanced Multi-Timeframe Strategy
- **ADX Period**: Trend strength calculation period (5-30)
- **ADX Threshold**: Minimum trend strength to trade (15-40)
- **BB Period**: Bollinger Bands period (10-30)
- **BB Std Dev**: Standard deviation multiplier (1.0-3.0)
- **MACD Fast**: Fast EMA period (8-20)
- **MACD Slow**: Slow EMA period (20-35)
- **Stop Loss (ATR x)**: Stop loss as multiple of ATR (1.0-4.0)
- **Take Profit (ATR x)**: Take profit as multiple of ATR (1.5-5.0)
- **Trail Stop (pips)**: Trailing stop distance (10-50 pips)
- **Trail Activation (pips)**: Profit needed to activate trailing (10-40 pips)

### Moving Average Crossover
- **Fast Period**: Fast moving average period (5-20)
- **Slow Period**: Slow moving average period (20-50)
- **Stop Loss (pips)**: Fixed stop loss in pips (20-100)
- **Take Profit (pips)**: Fixed take profit in pips (50-200)

### RSI Strategy
- **RSI Period**: RSI calculation period (10-20)
- **RSI Oversold**: Buy signal level (20-40)
- **RSI Overbought**: Sell signal level (60-80)
- **Stop Loss (pips)**: Fixed stop loss in pips (20-100)
- **Take Profit (pips)**: Fixed take profit in pips (50-200)

## 💡 Tips

1. **Start with Demo Account**: Always test with demo account first
2. **Small Positions**: Start with small position sizes
3. **Monitor Closely**: Watch the logs and positions panel
4. **Adjust Parameters**: Fine-tune parameters based on market conditions
5. **Use Advanced Strategy**: The Advanced Multi-Timeframe strategy is most robust
6. **Save Settings**: Parameters are saved when you click "Apply"

## 🔧 Troubleshooting

### Connection Issues
- Check your MT5 credentials
- Ensure MT5 terminal is installed
- Verify broker server name is correct

### Strategy Not Working
- Check the logs panel for errors
- Verify strategy file syntax is correct
- Make sure parameters are within valid ranges

### GUI Not Responding
- Check if trading thread is running
- Look for errors in logs
- Restart the application

## 📝 Customizing Strategies

### Creating Your Own Strategy

1. **Create New File**: Create a new file in `strategies/` folder
   ```python
   from strategies.base_strategy import BaseStrategy
   import pandas as pd
   
   class MyStrategy(BaseStrategy):
       def __init__(self, params=None):
           super().__init__('My Strategy', params)
       
       def should_enter(self, data):
           # Your entry logic
           return 'BUY' or 'SELL' or None
       
       def should_exit(self, position, current_data):
           # Your exit logic
           return True or False
       
       def generate_signals(self, data):
           # For backtesting
           return signals_df
   ```

2. **Add to GUI**: Edit `trading_gui.py` and add your strategy to the dropdown

3. **Test**: Use backtesting first before live trading

## ⚠️ Important Notes

- **Risk Warning**: Trading involves risk. Only trade with capital you can afford to lose
- **Demo First**: Always test strategies in demo account
- **Monitor**: Keep the GUI open while trading
- **Backup**: Keep backups of your strategy files

## 🆘 Support

If you encounter issues:
1. Check the logs panel for error messages
2. Verify all dependencies are installed
3. Ensure MT5 is properly configured
4. Review strategy file for syntax errors

---

**Enjoy trading!** 🚀

