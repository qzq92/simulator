# Monte Carlo Portfolio Simulator

A comprehensive Python-based Monte Carlo simulation framework for portfolio optimization and risk analysis. This simulator enables financial analysts and portfolio managers to perform sophisticated portfolio optimization using various objective functions and conduct Monte Carlo simulations to assess portfolio performance under different market scenarios.

## Overview

This Monte Carlo simulator provides a complete solution for:
- **Portfolio Optimization**: Find optimal asset allocations using multiple optimization strategies
- **Risk Analysis**: Perform Monte Carlo simulations to assess portfolio risk and performance
- **Asset Management**: Handle complex portfolio structures with multiple asset classes and types
- **Performance Evaluation**: Calculate key financial metrics including Sharpe ratio, VaR, and volatility

## Key Features

### Portfolio Optimization
- **Multiple Optimization Modes**:
  - Minimum Variance Optimization (MVO)
  - Maximum Sharpe Ratio Optimization
  - Value at Risk (VaR) Optimization
  - Maximum Arithmetic Return with VaR constraints
- **Flexible Asset Management**: Support for both asset classes and asset types
- **Constraint Handling**: Min/max weight constraints for individual assets and asset types
- **Efficient Frontier Calculation**: Generate efficient frontier plots for risk-return analysis

### Monte Carlo Simulation
- **Large-Scale Simulations**: Run thousands of iterations to model portfolio behavior
- **Correlated Random Variables**: Use Cholesky decomposition for realistic asset correlation modeling
- **Withdrawal Modeling**: Simulate periodic withdrawals with configurable frequency
- **Rebalancing**: Automatic portfolio rebalancing at specified intervals
- **Performance Metrics**: Calculate comprehensive performance statistics

### Risk Management
- **Value at Risk (VaR)**: Calculate portfolio VaR at 95% confidence level
- **Volatility Analysis**: Both annual and monthly volatility calculations
- **Sharpe Ratio**: Risk-adjusted return calculations
- **Confidence Intervals**: Statistical analysis of portfolio performance
- **Quantile Analysis**: Distribution analysis of portfolio outcomes

## Project Structure

```
Monte-carlo-simulator/
├── simulator/                    # Core simulation modules
│   ├── Asset.py                 # Individual asset class with return/volatility calculations
│   ├── Exchange.py              # Asset exchange management and correlation handling
│   ├── Portfolio.py             # Portfolio construction and weight management
│   ├── Simulator.py             # Main simulation engine and optimization
│   ├── Viz.py                   # Visualization utilities (deprecated)
│   └── Simulation Tutorial-Version 0.4.ipynb  # Comprehensive tutorial
├── Portfolio.xlsx               # Portfolio configuration and parameters
├── Sample Data.xlsx             # Sample asset data and correlations
├── Correlation.xlsx             # Asset correlation matrix
└── LICENSE                      # Apache 2.0 License
```

## Core Components

### Asset Class (`Asset.py`)
- Stores individual asset information (name, type, returns, volatility)
- Converts between annual and monthly metrics
- Generates random returns using normal distribution

### Exchange Class (`Exchange.py`)
- Manages available assets and their properties
- Handles correlation matrix operations
- Provides asset lookup and validation functions

### Portfolio Class (`Portfolio.py`)
- Constructs portfolios from available assets
- Manages weight constraints and validation
- Calculates portfolio-level metrics (covariance, returns)
- Supports three constraint modes:
  1. Asset class optimization only
  2. Asset type optimization only  
  3. Combined asset class and type optimization

### Simulator Class (`Simulator.py`)
- Main simulation engine with 1,170+ lines of sophisticated financial modeling
- Portfolio optimization using scipy.optimize
- Monte Carlo simulation with configurable parameters
- Performance evaluation and risk metrics calculation
- Withdrawal and rebalancing logic

## Usage

### Basic Setup
```python
# Import required modules
from simulator.Asset import Asset
from simulator.Exchange import Exchange
from simulator.Portfolio import Portfolio
from simulator.Simulator import Simulator

# Initialize components
exchange = Exchange("Sample Data.xlsx")
sim = Simulator("Portfolio.xlsx")
portfolio = Portfolio("Portfolio.xlsx", exchange, sim.toggle_)

# Initialize simulation
sim.initSim(portfolio, exchange, "Risk-Free Asset Name")
```

### Portfolio Optimization
```python
# Find optimal portfolio weights
w_mvo, met_mvo = sim.findOptimalPortfolio(mode='mvo')      # Minimum variance
w_ms, met_ms = sim.findOptimalPortfolio(mode='ms')         # Maximum Sharpe
w_var, met_var = sim.findOptimalPortfolio(mode='var')      # VaR optimization
w_mar, met_mar = sim.findOptimalPortfolio(mode='mar')      # Max return with VaR constraint
```

### Monte Carlo Simulation
```python
# Run Monte Carlo simulation
sim.simulateMC(portfolio, portfolio.weights_)

# Evaluate results
final_metrics = sim.evalPortfolio(portfolio)
quantiles = sim.evalFinalQuantiles()
confidence_interval = sim.evalConf(90, mode='conf')
```

## Configuration

The simulator uses Excel files for configuration:

- **Portfolio.xlsx**: Contains portfolio parameters, asset weights, and constraints
- **Sample Data.xlsx**: Asset data including returns, volatility, and correlations
- **Parameters Sheet**: Simulation settings (iterations, duration, withdrawal frequency)
- **Withdrawals Sheet**: Periodic withdrawal amounts and timing

## Mathematical Foundation

- **Portfolio Variance**: σ² = wᵀ × Σ × w
- **Sharpe Ratio**: (Rₚ - Rf) / σₚ
- **Value at Risk**: VaR = μ - Z₀.₀₅ × σ
- **Monte Carlo**: Uses Cholesky decomposition for correlated random variables
- **Rebalancing**: Maintains target asset allocation over time

## Dependencies

- Python 3.x
- NumPy
- Pandas
- SciPy
- Matplotlib (for visualization)

## License

This project is licensed under the Apache License 2.0 - see the LICENSE file for details.

## Tutorial

A comprehensive Jupyter notebook tutorial (`Simulation Tutorial-Version 0.4.ipynb`) is included that demonstrates:
- Basic setup and initialization
- Portfolio optimization examples
- Monte Carlo simulation workflows
- Performance evaluation techniques
- Data export and visualization

## Author

Created by QZQ

This simulator represents a sophisticated financial modeling tool suitable for professional portfolio management, risk analysis, and academic research in quantitative finance.
