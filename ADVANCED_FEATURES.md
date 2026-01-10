# Advanced Features Guide

This document provides a quick reference for all advanced features in the trading system.

## 🎯 Quick Start with Advanced Features

### 1. Advanced Live Trading

```bash
python main_advanced.py
```

**Features Enabled:**
- Multi-timeframe analysis (H1 trend + M15 entries)
- Trailing stops
- Break-even stops
- Kelly Criterion position sizing
- Portfolio optimization
- Real-time performance tracking

### 2. Advanced Backtesting

```bash
python backtest_advanced.py
```

**Includes:**
- Standard backtest with comprehensive metrics
- Walk-forward optimization (5 periods)
- Monte Carlo simulation (1000 simulations)
- Parameter optimization

## 📊 Key Advanced Features

### Kelly Criterion Position Sizing

Automatically calculates optimal position size based on:
- Win rate
- Average win vs average loss
- Uses a fraction (25% default) for safety

**Enable in code:**
```python
risk_manager = RiskManager(
    account_balance=10000,
    use_kelly=True,
    kelly_fraction=0.25  # Use 25% of Kelly
)
```

### Volatility-Based Sizing

Position sizes adjust automatically based on ATR:
- High volatility → Smaller positions
- Low volatility → Normal positions

**Automatic** - No configuration needed when using ATR-based strategies.

### Multi-Timeframe Analysis

**How it works:**
1. Higher timeframe (H1/H4) determines trend direction
2. Lower timeframe (M15/M30) provides entry signals
3. Only enters when both timeframes align

**Example:**
```python
strategy = AdvancedMultiTimeframeStrategy({
    'higher_tf_period': 60,  # H1
    'lower_tf_period': 15,   # M15
})
```

### Trailing Stops

**Configuration:**
```python
strategy.params = {
    'use_trailing_stop': True,
    'trail_stop_pips': 30,           # Stop distance
    'trail_activation_pips': 20       # Profit needed to activate
}
```

**How it works:**
- Once profit reaches activation level, stop follows price
- Protects profits while allowing for further gains

### Break-Even Stops

**Configuration:**
```python
strategy.params = {
    'use_break_even': True,
    'break_even_pips': 30  # Profit needed to move stop to entry
}
```

**How it works:**
- Once profit reaches threshold, stop moves to entry price
- Eliminates risk on winning trades

### Portfolio Optimization

**Automatic Features:**
- Calculates optimal position sizes across pairs
- Considers correlations between pairs
- Maximizes Sharpe ratio

**Manual Usage:**
```python
from utils.portfolio_optimizer import PortfolioOptimizer

optimizer = PortfolioOptimizer()
returns = optimizer.calculate_returns(price_data)
optimizer.calculate_covariance_matrix(returns)

weights = optimizer.optimize_portfolio(
    symbols=['EURUSD', 'GBPUSD', 'USDJPY'],
    method='sharpe'  # or 'min_variance'
)
```

### Walk-Forward Optimization

**Purpose:** Prevents overfitting by testing on out-of-sample data

**Process:**
1. Split data into training (70%) and testing (30%)
2. Optimize parameters on training data
3. Test on out-of-sample data
4. Repeat for multiple periods
5. Report average performance

**Example:**
```python
param_grid = {
    'adx_threshold': [20, 25, 30],
    'stop_loss_atr_mult': [1.5, 2.0, 2.5]
}

results = backtester.walk_forward_optimization(
    data, symbol, param_grid,
    train_ratio=0.7,
    n_periods=5
)
```

### Monte Carlo Simulation

**Purpose:** Simulates thousands of possible trade sequences

**What it shows:**
- Probability of profit
- Confidence intervals
- Worst/best case scenarios
- Mean expected outcome

**Example Output:**
```
Mean Final Balance: $12,450.00
95% Confidence Interval: $8,200.00 - $18,500.00
Probability of Profit: 78.5%
Worst Case: $6,800.00
Best Case: $22,100.00
```

### Market Regime Detection

**Detects:**
- **TRENDING**: Strong directional movement
- **RANGING**: Sideways movement
- **VOLATILE**: High volatility periods
- **TRENDING_VOLATILE**: Strong trend with high volatility

**Usage:**
```python
from utils.indicators import detect_market_regime

regime = detect_market_regime(data, lookback=50)
# Returns: 'TRENDING', 'RANGING', 'VOLATILE', etc.
```

### Performance Analytics

**Metrics Tracked:**
- **Returns**: Total return, average return
- **Risk**: Max drawdown, drawdown duration, VaR
- **Risk-Adjusted**: Sharpe, Sortino, Calmar ratios
- **Trade Stats**: Win rate, profit factor, expectancy
- **Portfolio**: Diversification ratio, correlation risk

**Get Report:**
```python
report = engine.get_performance_report()
print(report)
```

### Real-Time Dashboard

**Features:**
- Live account status
- Position tracking
- Risk metrics
- Performance metrics
- Alert system

**Usage:**
```python
from monitoring.dashboard import TradingDashboard

dashboard = TradingDashboard(engine)
print(dashboard.format_dashboard())
dashboard.export_json('dashboard.json')
```

## 🔧 Advanced Indicators

All available in `utils/indicators.py`:

- **ATR**: Average True Range (volatility)
- **ADX**: Average Directional Index (trend strength)
- **Bollinger Bands**: Volatility bands
- **MACD**: Moving Average Convergence Divergence
- **Stochastic**: Overbought/oversold
- **Ichimoku**: Complete Ichimoku Cloud
- **CCI**: Commodity Channel Index
- **Support/Resistance**: Automatic level detection
- **Fibonacci**: Retracement levels

**Example:**
```python
from utils.indicators import calculate_adx, calculate_macd

adx, plus_di, minus_di = calculate_adx(data, period=14)
macd, signal, hist = calculate_macd(data, fast=12, slow=26)
```

## 📈 Strategy Parameters

### AdvancedMultiTimeframeStrategy

```python
{
    # Timeframes
    'higher_tf_period': 60,      # Higher timeframe (H1)
    'lower_tf_period': 15,       # Lower timeframe (M15)
    
    # ADX Settings
    'adx_period': 14,
    'adx_threshold': 25,         # Minimum trend strength
    
    # Bollinger Bands
    'bb_period': 20,
    'bb_std': 2.0,
    
    # MACD Settings
    'macd_fast': 12,
    'macd_slow': 26,
    
    # Stochastic
    'stoch_period': 14,
    
    # Risk Management
    'stop_loss_atr_mult': 2.0,   # Stop loss = 2x ATR
    'take_profit_atr_mult': 3.0, # Take profit = 3x ATR
    
    # Order Management
    'use_trailing_stop': True,
    'trail_stop_pips': 30,
    'trail_activation_pips': 20,
    'use_break_even': True,
    'break_even_pips': 30,
    
    # Market Regime
    'trade_ranging': False       # Don't trade in ranging markets
}
```

## 🛡️ Risk Management Settings

### RiskManager Configuration

```python
risk_manager = RiskManager(
    account_balance=10000,
    risk_per_trade=0.02,          # 2% risk per trade
    max_positions=3,              # Max concurrent positions
    max_daily_loss=0.05,         # 5% max daily loss
    max_drawdown=0.15,            # 15% max drawdown
    use_kelly=True,               # Enable Kelly Criterion
    kelly_fraction=0.25,         # Use 25% of Kelly
    volatility_lookback=20        # Volatility calculation period
)
```

## 📊 Backtesting Best Practices

1. **Use Walk-Forward**: Always use walk-forward optimization for robust results
2. **Monte Carlo**: Run Monte Carlo to understand outcome distributions
3. **Multiple Periods**: Test across different market conditions
4. **Out-of-Sample**: Never optimize on test data
5. **Consistency**: Check consistency metrics across periods

## 🚨 Alerts Configuration

```python
dashboard.alert_thresholds = {
    'max_drawdown_alert': 0.10,   # Alert at 10% drawdown
    'daily_loss_alert': 0.03,     # Alert at 3% daily loss
    'position_count_alert': 5,    # Alert at 5 positions
    'large_loss_alert': 500       # Alert at $500 loss
}
```

## 💡 Tips for Professional Trading

1. **Start Small**: Test with small position sizes first
2. **Use Demo**: Always test in demo account before live
3. **Monitor Closely**: Use the dashboard to monitor performance
4. **Review Regularly**: Analyze performance reports weekly
5. **Adjust Parameters**: Fine-tune based on market conditions
6. **Risk First**: Never risk more than you can afford to lose
7. **Diversify**: Trade multiple pairs with low correlation
8. **Stay Disciplined**: Let the system work, avoid manual intervention

## 🔍 Troubleshooting

### Kelly Criterion Not Working
- Ensure you have trade history (at least 10-20 trades)
- Check that win_rate, avg_win, avg_loss are being calculated

### Portfolio Optimization Fails
- Ensure you have sufficient historical data (500+ bars)
- Check that returns are being calculated correctly

### Walk-Forward Takes Too Long
- Reduce parameter grid size
- Use fewer periods
- Reduce data size

### Alerts Not Triggering
- Check alert thresholds in dashboard
- Verify metrics are being calculated

## 📚 Further Reading

- **Kelly Criterion**: Optimal position sizing theory
- **Modern Portfolio Theory**: Portfolio optimization
- **Walk-Forward Analysis**: Robust backtesting methodology
- **Monte Carlo Simulation**: Statistical analysis
- **Multi-Timeframe Analysis**: Trading methodology

---

**Remember**: These are advanced features for professional traders. Always test thoroughly and understand the risks involved.

