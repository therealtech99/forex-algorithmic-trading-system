"""
Portfolio Optimization Module
Optimizes position sizing and allocation across multiple currency pairs
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from scipy.optimize import minimize

logger = logging.getLogger(__name__)

class PortfolioOptimizer:
    """
    Portfolio optimization using Modern Portfolio Theory
    Optimizes position sizes to maximize Sharpe ratio or minimize risk
    """
    
    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate  # Annual risk-free rate
        self.returns_data = {}
        self.covariance_matrix = None
        self.expected_returns = None
        
    def calculate_returns(self, price_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Calculate returns for all symbols
        price_data: {symbol: DataFrame with 'close' column}
        """
        returns_dict = {}
        for symbol, data in price_data.items():
            if 'close' in data.columns:
                returns_dict[symbol] = data['close'].pct_change().dropna()
        
        if returns_dict:
            returns_df = pd.DataFrame(returns_dict)
            self.returns_data = returns_df
            return returns_df
        return pd.DataFrame()
    
    def calculate_covariance_matrix(self, returns: pd.DataFrame = None) -> pd.DataFrame:
        """Calculate covariance matrix of returns"""
        if returns is None:
            returns = self.returns_data
        
        if returns.empty:
            return pd.DataFrame()
        
        self.covariance_matrix = returns.cov()
        return self.covariance_matrix
    
    def calculate_expected_returns(self, returns: pd.DataFrame = None) -> pd.Series:
        """Calculate expected returns (mean returns)"""
        if returns is None:
            returns = self.returns_data
        
        if returns.empty:
            return pd.Series()
        
        # Annualize returns (assuming daily data)
        self.expected_returns = returns.mean() * 252
        return self.expected_returns
    
    def optimize_portfolio(self, symbols: List[str], method: str = 'sharpe',
                          constraints: Dict = None) -> Dict:
        """
        Optimize portfolio weights
        method: 'sharpe' (maximize Sharpe ratio) or 'min_variance' (minimize variance)
        """
        if not symbols or len(symbols) == 0:
            return {}
        
        # Filter returns for available symbols
        available_symbols = [s for s in symbols if s in self.returns_data.columns]
        if not available_symbols:
            logger.warning("No returns data available for optimization")
            return {}
        
        if len(available_symbols) == 1:
            return {available_symbols[0]: 1.0}
        
        # Prepare data
        returns = self.returns_data[available_symbols]
        cov_matrix = returns.cov().values * 252  # Annualize
        exp_returns = returns.mean().values * 252  # Annualize
        
        n = len(available_symbols)
        
        # Objective function
        if method == 'sharpe':
            def objective(weights):
                portfolio_return = np.dot(weights, exp_returns)
                portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
                sharpe = (portfolio_return - self.risk_free_rate) / portfolio_std
                return -sharpe  # Minimize negative Sharpe
        else:  # min_variance
            def objective(weights):
                portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
                return portfolio_std
        
        # Constraints
        constraints_list = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]  # Weights sum to 1
        
        if constraints:
            if 'max_weight' in constraints:
                bounds = [(0, constraints['max_weight']) for _ in range(n)]
            else:
                bounds = [(0, 1) for _ in range(n)]
        else:
            bounds = [(0, 1) for _ in range(n)]
        
        # Initial guess (equal weights)
        x0 = np.array([1.0 / n] * n)
        
        # Optimize
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds,
                            constraints=constraints_list)
            
            if result.success:
                weights = dict(zip(available_symbols, result.x))
                # Calculate portfolio metrics
                portfolio_return = np.dot(result.x, exp_returns)
                portfolio_std = np.sqrt(np.dot(result.x.T, np.dot(cov_matrix, result.x)))
                sharpe_ratio = (portfolio_return - self.risk_free_rate) / portfolio_std if portfolio_std > 0 else 0
                
                return {
                    'weights': weights,
                    'expected_return': portfolio_return,
                    'volatility': portfolio_std,
                    'sharpe_ratio': sharpe_ratio
                }
            else:
                logger.warning(f"Optimization failed: {result.message}")
                return self._equal_weights(available_symbols)
        except Exception as e:
            logger.error(f"Optimization error: {e}")
            return self._equal_weights(available_symbols)
    
    def _equal_weights(self, symbols: List[str]) -> Dict:
        """Return equal weights as fallback"""
        weight = 1.0 / len(symbols)
        return {
            'weights': {s: weight for s in symbols},
            'expected_return': 0,
            'volatility': 0,
            'sharpe_ratio': 0
        }
    
    def calculate_portfolio_risk(self, weights: Dict[str, float],
                                 covariance_matrix: pd.DataFrame = None) -> float:
        """Calculate portfolio risk (standard deviation)"""
        if covariance_matrix is None:
            covariance_matrix = self.covariance_matrix
        
        if covariance_matrix is None or covariance_matrix.empty:
            return 0.0
        
        # Filter to symbols in weights
        symbols = list(weights.keys())
        available_symbols = [s for s in symbols if s in covariance_matrix.index]
        
        if not available_symbols:
            return 0.0
        
        cov_subset = covariance_matrix.loc[available_symbols, available_symbols]
        weight_vector = np.array([weights[s] for s in available_symbols])
        
        portfolio_variance = np.dot(weight_vector.T, np.dot(cov_subset.values, weight_vector))
        return np.sqrt(portfolio_variance)
    
    def calculate_correlation_matrix(self, returns: pd.DataFrame = None) -> pd.DataFrame:
        """Calculate correlation matrix"""
        if returns is None:
            returns = self.returns_data
        
        if returns.empty:
            return pd.DataFrame()
        
        return returns.corr()
    
    def get_diversification_benefit(self, weights: Dict[str, float]) -> float:
        """
        Calculate diversification benefit
        Returns ratio of weighted average risk to portfolio risk
        """
        if not weights or len(weights) == 1:
            return 1.0
        
        # Calculate weighted average individual risk
        individual_risks = {}
        for symbol in weights.keys():
            if symbol in self.returns_data.columns:
                individual_risks[symbol] = self.returns_data[symbol].std() * np.sqrt(252)
        
        if not individual_risks:
            return 1.0
        
        weighted_avg_risk = sum(weights[s] * individual_risks[s] 
                              for s in weights.keys() if s in individual_risks)
        
        # Calculate portfolio risk
        portfolio_risk = self.calculate_portfolio_risk(weights)
        
        if portfolio_risk == 0:
            return 1.0
        
        diversification_ratio = weighted_avg_risk / portfolio_risk
        return diversification_ratio

