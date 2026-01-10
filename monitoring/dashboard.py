"""
Real-time Monitoring Dashboard
Provides real-time monitoring and alerts for trading system
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class TradingDashboard:
    """
    Real-time monitoring dashboard with:
    - Live position tracking
    - Performance metrics
    - Risk alerts
    - Trade notifications
    """
    
    def __init__(self, trading_engine):
        self.engine = trading_engine
        self.alerts = []
        self.alert_thresholds = {
            'max_drawdown_alert': 0.10,  # 10%
            'daily_loss_alert': 0.03,     # 3%
            'position_count_alert': 5,
            'large_loss_alert': 500       # $500
        }
    
    def get_dashboard_data(self) -> Dict:
        """Get current dashboard data"""
        status = self.engine.get_status()
        risk_metrics = status.get('risk_metrics', {})
        perf_metrics = status.get('performance_metrics', {})
        
        # Check for alerts
        alerts = self._check_alerts(status, risk_metrics, perf_metrics)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'account': {
                'balance': status.get('account_balance', 0),
                'equity': status.get('equity', 0),
                'profit': status.get('profit', 0),
                'margin_used': status.get('account_balance', 0) - status.get('equity', 0)
            },
            'positions': {
                'count': status.get('positions_count', 0),
                'details': status.get('positions', [])
            },
            'risk': {
                'drawdown': risk_metrics.get('drawdown', 0),
                'daily_pnl': risk_metrics.get('daily_pnl', 0),
                'portfolio_var': status.get('portfolio_risk', {}).get('portfolio_var', 0)
            },
            'performance': {
                'total_return': perf_metrics.get('total_return_pct', 0),
                'win_rate': perf_metrics.get('win_rate_pct', 0),
                'sharpe_ratio': perf_metrics.get('sharpe_ratio', 0),
                'profit_factor': perf_metrics.get('profit_factor', 0)
            },
            'alerts': alerts,
            'strategy': status.get('strategy', 'Unknown')
        }
    
    def _check_alerts(self, status: Dict, risk_metrics: Dict, perf_metrics: Dict) -> List[Dict]:
        """Check for alert conditions"""
        alerts = []
        current_time = datetime.now()
        
        # Drawdown alert
        drawdown = risk_metrics.get('drawdown', 0)
        if drawdown > self.alert_thresholds['max_drawdown_alert']:
            alerts.append({
                'type': 'WARNING',
                'message': f"High drawdown detected: {drawdown*100:.2f}%",
                'timestamp': current_time.isoformat()
            })
        
        # Daily loss alert
        daily_pnl = risk_metrics.get('daily_pnl', 0)
        if daily_pnl < -abs(self.alert_thresholds['daily_loss_alert'] * risk_metrics.get('account_balance', 0)):
            alerts.append({
                'type': 'WARNING',
                'message': f"Daily loss limit approaching: ${daily_pnl:.2f}",
                'timestamp': current_time.isoformat()
            })
        
        # Position count alert
        position_count = status.get('positions_count', 0)
        if position_count >= self.alert_thresholds['position_count_alert']:
            alerts.append({
                'type': 'INFO',
                'message': f"High position count: {position_count}",
                'timestamp': current_time.isoformat()
            })
        
        # Check for large losses in recent trades
        if perf_metrics.get('largest_loss', 0) < -self.alert_thresholds['large_loss_alert']:
            alerts.append({
                'type': 'WARNING',
                'message': f"Large loss detected: ${perf_metrics.get('largest_loss', 0):.2f}",
                'timestamp': current_time.isoformat()
            })
        
        return alerts
    
    def format_dashboard(self) -> str:
        """Format dashboard as text output"""
        data = self.get_dashboard_data()
        
        dashboard = f"""
{'='*70}
FOREX ALGORITHMIC TRADING DASHBOARD
{'='*70}
Timestamp: {data['timestamp']}
Strategy: {data['strategy']}

ACCOUNT STATUS:
  Balance:        ${data['account']['balance']:,.2f}
  Equity:         ${data['account']['equity']:,.2f}
  Profit:         ${data['account']['profit']:,.2f}
  Margin Used:    ${data['account']['margin_used']:,.2f}

POSITIONS:
  Open Positions: {data['positions']['count']}
  
RISK METRICS:
  Drawdown:       {data['risk']['drawdown']*100:.2f}%
  Daily P&L:      ${data['risk']['daily_pnl']:,.2f}
  Portfolio VaR:  ${data['risk']['portfolio_var']:,.2f}

PERFORMANCE:
  Total Return:   {data['performance']['total_return']:.2f}%
  Win Rate:       {data['performance']['win_rate']:.2f}%
  Sharpe Ratio:   {data['performance']['sharpe_ratio']:.2f}
  Profit Factor:  {data['performance']['profit_factor']:.2f}

ALERTS:
"""
        if data['alerts']:
            for alert in data['alerts']:
                dashboard += f"  [{alert['type']}] {alert['message']}\n"
        else:
            dashboard += "  No alerts\n"
        
        dashboard += f"{'='*70}\n"
        
        return dashboard
    
    def export_json(self, filepath: str):
        """Export dashboard data to JSON file"""
        data = self.get_dashboard_data()
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Dashboard data exported to {filepath}")

