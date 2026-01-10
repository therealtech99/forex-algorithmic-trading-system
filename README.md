# Advanced Forex Algorithmic Trading System

A professional-grade algorithmic trading system for forex markets with advanced features including multi-timeframe analysis, portfolio optimization, walk-forward backtesting, and comprehensive risk management.

## 🚀 Advanced Features

### Core Trading Features
- **Multiple Broker Support**: MetaTrader5 integration (easily extensible to OANDA, Interactive Brokers, etc.)
- **Advanced Strategy Framework**: Base class for creating sophisticated trading strategies
- **Multi-Timeframe Analysis**: Higher timeframe for trend, lower timeframe for entries
- **Advanced Technical Indicators**: ADX, Bollinger Bands, MACD, Stochastic, Ichimoku, ATR, and more
- **Market Regime Detection**: Automatically detects trending, ranging, and volatile market conditions

### Risk Management
- **Kelly Criterion**: Optimal position sizing based on win rate and risk/reward
- **Volatility-Based Sizing**: Adjusts position size based on market volatility (ATR)
- **Correlation Analysis**: Prevents overexposure to correlated currency pairs
- **Portfolio-Level Risk**: Calculates portfolio VaR and diversification metrics
- **Advanced Position Sizing**: Multiple methods (fixed risk, Kelly, volatility-adjusted)
- **Drawdown Protection**: Multiple layers of drawdown limits

### Order Management
- **Trailing Stops**: Dynamic stop loss that follows price
- **Break-Even Stops**: Automatically moves stop to entry after profit threshold
- **Partial Exits**: Take profits at multiple levels
- **ATR-Based Stops**: Dynamic stop loss and take profit based on volatility

### Backtesting & Optimization
- **Walk-Forward Optimization**: Robust parameter optimization with out-of-sample testing
- **Monte Carlo Simulation**: Simulates thousands of possible outcome sequences
- **Parameter Grid Search**: Automated parameter optimization
- **Performance Analytics**: Comprehensive metrics including Sharpe, Sortino, Calmar ratios

### Portfolio Management
- **Portfolio Optimization**: Modern Portfolio Theory for optimal allocation
- **Correlation Matrix**: Real-time correlation tracking between pairs
- **Diversification Analysis**: Measures portfolio diversification benefits
- **Multi-Asset Support**: Trade multiple currency pairs simultaneously

### Performance Analytics
- **Comprehensive Metrics**: Win rate, profit factor, expectancy, recovery factor
- **Risk-Adjusted Returns**: Sharpe, Sortino, Calmar ratios
- **Drawdown Analysis**: Maximum drawdown and duration tracking
- **Trade Statistics**: Detailed trade-by-trade analysis
- **Performance Reports**: Formatted reports with all key metrics

### Monitoring & Alerts
- **Real-Time Dashboard**: Live monitoring of positions, risk, and performance
- **Alert System**: Configurable alerts for drawdown, losses, position count
- **JSON Export**: Export dashboard data for external analysis

## 📦 Installation

1. **Navigate to the project directory**:
```bash
cd D:\Algotest
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Setup environment variables**:
```bash
# Copy the template
copy env_template.txt .env

# Edit .env with your broker credentials
```

## ⚙️ Configuration

Edit the `.env` file with your broker credentials:

```env
MT5_LOGIN=your_mt5_login
MT5_PASSWORD=your_mt5_password
MT5_SERVER=your_mt5_server
ACCOUNT_BALANCE=10000
RISK_PER_TRADE=0.02
MAX_POSITIONS=3
TRADING_PAIRS=EURUSD,GBPUSD,USDJPY,AUDUSD
```

## 🎯 Usage

### Running Advanced Live Trading

```bash
python main_advanced.py
```

The advanced system includes:
- Multi-timeframe analysis
- Trailing stops and break-even management
- Kelly Criterion position sizing
- Portfolio optimization
- Real-time performance tracking
- Advanced risk management

### Running Standard Live Trading

```bash
python main.py
```

### Running Advanced Backtests

```bash
python backtest_advanced.py
```

This includes:
- Standard backtesting
- Walk-forward optimization
- Monte Carlo simulation
- Comprehensive performance reports

### Running Standard Backtests

```bash
python backtest_main.py
```

## 📊 Advanced Strategy Example

The system includes an `AdvancedMultiTimeframeStrategy` that demonstrates:

```python
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy

strategy = AdvancedMultiTimeframeStrategy({
    'higher_tf_period': 60,      # H1 for trend direction
    'lower_tf_period': 15,      # M15 for entry timing
    'adx_period': 14,
    'adx_threshold': 25,         # Minimum trend strength
    'bb_period': 20,
    'bb_std': 2.0,
    'macd_fast': 12,
    'macd_slow': 26,
    'stop_loss_atr_mult': 2.0,  # 2x ATR for stop loss
    'take_profit_atr_mult': 3.0, # 3x ATR for take profit
    'use_trailing_stop': True,
    'trail_stop_pips': 30,
    'use_break_even': True,
    'break_even_pips': 30
})
```

## 🛡️ Advanced Risk Management

### Kelly Criterion
```python
risk_manager = RiskManager(
    account_balance=10000,
    risk_per_trade=0.02,
    use_kelly=True,          # Enable Kelly Criterion
    kelly_fraction=0.25      # Use 25% of Kelly for safety
)
```

### Volatility-Based Sizing
Position sizes automatically adjust based on ATR (Average True Range) to account for market volatility.

### Correlation Limits
The system prevents opening positions in highly correlated pairs to avoid overexposure.

## 📈 Performance Metrics

The system tracks comprehensive performance metrics:

- **Return Metrics**: Total return, average return per trade
- **Risk Metrics**: Max drawdown, drawdown duration, portfolio VaR
- **Risk-Adjusted**: Sharpe ratio, Sortino ratio, Calmar ratio
- **Trade Statistics**: Win rate, profit factor, expectancy
- **Portfolio Metrics**: Diversification ratio, correlation risk

## 📁 Project Structure

```
D:\Algotest\
├── brokers/
│   └── mt5_broker.py              # MetaTrader5 integration
├── strategies/
│   ├── base_strategy.py           # Base strategy class
│   ├── moving_average_crossover.py
│   ├── rsi_strategy.py
│   └── advanced_multi_timeframe.py # Advanced multi-TF strategy
├── utils/
│   ├── indicators.py              # Advanced technical indicators
│   ├── portfolio_optimizer.py     # Portfolio optimization
│   ├── performance_analytics.py   # Performance metrics
│   └── order_manager.py            # Advanced order management
├── monitoring/
│   └── dashboard.py                # Real-time monitoring
├── config.py                       # Configuration management
├── risk_manager.py                 # Advanced risk management
├── trading_engine.py               # Standard trading engine
├── advanced_trading_engine.py      # Advanced trading engine
├── backtester.py                   # Standard backtester
├── advanced_backtester.py          # Advanced backtester
├── main.py                         # Standard live trading
├── main_advanced.py                # Advanced live trading
├── backtest_main.py                # Standard backtesting
├── backtest_advanced.py            # Advanced backtesting
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🔧 Strategy Development

Create custom strategies by inheriting from `BaseStrategy`:

```python
from strategies.base_strategy import BaseStrategy
from utils.indicators import calculate_adx, calculate_macd
import pandas as pd

class MyAdvancedStrategy(BaseStrategy):
    def __init__(self, params=None):
        super().__init__('My Advanced Strategy', params)
    
    def should_enter(self, data, higher_tf_data=None):
        # Multi-timeframe analysis
        adx, plus_di, minus_di = calculate_adx(data, period=14)
        macd, signal, hist = calculate_macd(data)
        
        # Your advanced entry logic
        if adx.iloc[-1] > 25 and macd.iloc[-1] > signal.iloc[-1]:
            return 'BUY'
        return None
    
    def should_exit(self, position, current_data):
        # Your exit logic
        return False
    
    def generate_signals(self, data):
        # Generate signals for backtesting
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0
        # Your signal generation logic
        return signals
```

## 📊 Walk-Forward Optimization

The advanced backtester includes walk-forward optimization:

```python
from advanced_backtester import AdvancedBacktester
from strategies.advanced_multi_timeframe import AdvancedMultiTimeframeStrategy

backtester = AdvancedBacktester(AdvancedMultiTimeframeStrategy)

param_grid = {
    'adx_threshold': [20, 25, 30],
    'stop_loss_atr_mult': [1.5, 2.0, 2.5],
    'take_profit_atr_mult': [2.5, 3.0, 3.5]
}

results = backtester.walk_forward_optimization(
    data, symbol, param_grid, 
    train_ratio=0.7,  # 70% training, 30% testing
    n_periods=5        # 5 walk-forward periods
)
```

## ⚠️ Important Notes

**Risk Warning**: Algorithmic trading involves substantial risk. Only trade with capital you can afford to lose. Past performance does not guarantee future results.

**Testing**: Always test strategies thoroughly in backtesting and demo accounts before using real money.

**Broker Requirements**: You need a MetaTrader5 account with a broker that supports algorithmic trading.

**Kelly Criterion**: While powerful, Kelly Criterion can be aggressive. The system uses a fraction (default 25%) for safety.

## 🎓 Key Concepts

### Multi-Timeframe Analysis
- Higher timeframe (H1/H4) determines trend direction
- Lower timeframe (M15/M30) provides entry timing
- Reduces false signals and improves entry quality

### Walk-Forward Optimization
- Prevents overfitting by testing on out-of-sample data
- More robust than simple optimization
- Provides consistency metrics across periods

### Portfolio Optimization
- Optimizes position sizes across multiple pairs
- Considers correlations between pairs
- Maximizes Sharpe ratio or minimizes risk

### Market Regime Detection
- Adapts strategy behavior to market conditions
- Trending markets: Follow trends
- Ranging markets: Range-bound strategies
- Volatile markets: Adjust position sizes

## 📝 License

This project is for educational purposes. Use at your own risk.

## 🔄 Updates

### Version 2.0 - Advanced Features
- Added multi-timeframe analysis
- Implemented Kelly Criterion
- Added portfolio optimization
- Walk-forward backtesting
- Monte Carlo simulation
- Advanced order management
- Real-time monitoring dashboard
- Comprehensive performance analytics
