# 🚀 Quick Start - Desktop Trading App

## Launch the Application

### Option 1: Use the Batch File (Easiest)
1. **Double-click** `Forex_Trading_System.bat` in this folder
2. The GUI application will open

### Option 2: Create Desktop Shortcut
1. **Double-click** `setup_desktop_shortcut.bat`
2. This will create a shortcut on your desktop
3. **Double-click** the desktop shortcut to launch

### Option 3: Command Line
```bash
python trading_gui.py
```

## First Time Setup

### 1. Connect to Your Broker
- Enter your **MT5 Login** (account number)
- Enter your **MT5 Password**
- Enter your **MT5 Server** (from your broker)
- Click **"Connect"**
- Wait for green "Connected" status

### 2. Choose Your Strategy
- Select from dropdown:
  - **Advanced Multi-Timeframe** ⭐ (Recommended - most advanced)
  - **Moving Average Crossover** (Simple trend following)
  - **RSI Strategy** (Mean reversion)

### 3. Adjust Parameters (Optional)
- Use the sliders to adjust strategy parameters
- Values update in real-time
- Click **"Apply Parameters"** to save

### 4. Start Trading
- Click **"▶ Start Trading"**
- Watch the real-time updates:
  - Account balance and equity
  - Open positions
  - Trading logs

## 🎨 GUI Features

### Left Panel
- **Connection**: Enter MT5 credentials
- **Trading Control**: Start/Stop buttons
- **Strategy Selection**: Choose your strategy
- **Edit Strategy**: Open strategy file for editing

### Right Panel
- **Account Information**: Live account stats
- **Open Positions**: All active trades

### Bottom Panel
- **Strategy Parameters**: Adjust with sliders
- **Trading Logs**: Real-time system logs

## ✏️ Editing Strategies

### Quick Edit
1. Click **"📝 Edit Strategy File"** button
2. File opens in your default editor
3. Make changes and save
4. Restart trading to apply

### Manual Edit
1. Go to **File → Open Strategy File**
2. Or navigate to `strategies/` folder
3. Edit any `.py` file
4. Save and restart

### Create New Strategy
1. Copy an existing strategy file
2. Modify the logic
3. Add it to the GUI dropdown (edit `trading_gui.py`)
4. Test in demo account first!

## 📊 Understanding Parameters

### Advanced Multi-Timeframe (Recommended)
- **ADX Threshold**: Higher = only strong trends (25-30 is good)
- **Stop Loss (ATR x)**: 2.0 = 2x Average True Range
- **Take Profit (ATR x)**: 3.0 = 3x ATR (1.5:1 risk/reward)
- **Trail Stop**: Distance stop follows price (30 pips is good)

### Moving Average Crossover
- **Fast Period**: Shorter = more signals (10-15)
- **Slow Period**: Longer = fewer but better signals (30-50)
- **Stop Loss**: Fixed in pips (50-100)

### RSI Strategy
- **RSI Oversold**: Buy when RSI below this (30)
- **RSI Overbought**: Sell when RSI above this (70)

## 💡 Pro Tips

1. **Start Small**: Use demo account and small positions
2. **Monitor**: Keep GUI open while trading
3. **Logs**: Check logs panel for errors or info
4. **Parameters**: Adjust based on market conditions
5. **Backup**: Save your strategy files

## ⚠️ Important

- **Always test in demo account first!**
- **Only trade with money you can afford to lose**
- **Keep the GUI open while trading**
- **Monitor positions regularly**

## 🆘 Troubleshooting

**Can't Connect?**
- Check MT5 credentials
- Ensure MT5 terminal is installed
- Verify server name is correct

**Strategy Not Working?**
- Check logs for errors
- Verify parameters are valid
- Test in demo account first

**GUI Freezes?**
- Check if trading thread is running
- Look for errors in logs
- Restart the application

## 📁 File Locations

- **Strategies**: `strategies/` folder
- **Config**: `config.py`
- **Logs**: Check logs panel or `trading_log_YYYYMMDD.log`

---

**Ready to trade? Launch the app and start!** 🎯

