# Quick Start Guide

## Step 1: Install Dependencies

```bash
cd D:\Algotest
pip install -r requirements.txt
```

## Step 2: Setup MetaTrader5

1. Download and install MetaTrader5 from your broker
2. Create a demo account (recommended for testing)
3. Note your login credentials

## Step 3: Configure Environment

1. Copy the environment template:
```powershell
# In PowerShell (from D:\Algotest directory):
Copy-Item env_template.txt .env
```

2. Edit `.env` file with your MT5 credentials:
```
MT5_LOGIN=12345678
MT5_PASSWORD=your_password
MT5_SERVER=YourBroker-Demo
ACCOUNT_BALANCE=10000
RISK_PER_TRADE=0.02
```

## Step 4: Test Backtesting First

Before live trading, test your strategy:

```bash
python backtest_main.py
```

This will:
- Connect to MT5
- Download historical data
- Run backtest
- Show performance metrics

## Step 5: Start Live Trading

Once you're satisfied with backtest results:

```bash
python main.py
```

The system will:
- Connect to your broker
- Start monitoring markets
- Execute trades automatically
- Log everything to `trading_log_YYYYMMDD.log`

## Important Safety Tips

1. **Always start with a demo account**
2. **Test strategies thoroughly in backtesting**
3. **Start with small risk (1-2% per trade)**
4. **Monitor the system regularly**
5. **Set stop losses on all trades**

## Customizing Strategies

Edit `main.py` to change strategies:

```python
# Change from MovingAverageCrossover to RSIStrategy:
strategy = RSIStrategy({
    'rsi_period': 14,
    'oversold': 30,
    'overbought': 70,
    'stop_loss_pips': 50,
    'take_profit_pips': 100
})
```

## Monitoring

- Check logs: `trading_log_YYYYMMDD.log`
- Monitor positions in MT5 terminal
- Review account balance and equity

## Stopping the System

Press `Ctrl+C` to safely stop the trading engine.

