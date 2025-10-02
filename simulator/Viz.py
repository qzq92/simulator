# -*- coding: utf-8 -*-
"""
Created on Mon Jul 12 14:12:22 2021

@author: LTA_LEONGH
@brief: This class is no longer in use as the visualisation has been separated out into another jupyter notebook
"""

import matplotlib.pyplot as plt
import numpy as np

from Asset import Asset 
from Portfolio import Portfolio 
from Exchange import Exchange
from Simulator import Simulator 

# Get figure for efficient frontier 
def vizEfficientFrontier(sim, N): 
    met, weights = sim.calcEfficientFrontier(N)
    fig = plt.figure(figsize=(80, 60))
    plt.rcParams.update({'font.size' : 50})
    plt.scatter(x=met[:, 1], y=met[:, 0], c=met[:,2], 
                cmap='RdYlBu')
    plt.grid(True)
    plt.xlabel("Volatility (Standard Deviation)")
    plt.ylabel("Expected returns (%)")
    plt.title("Resulting Frontier")
    return fig

# Get figure for Monte Carlo simulation results 
def vizMonteCarlo(sim, portfolioCumAmt): 
    portfolioPerf = sim.normalizePortfolioReturn(portfolioCumAmt)
    fig = plt.figure(figsize=(80,60))
    plt.rcParams.update({'font.size' : 50})
    plt.plot(np.transpose(portfolioPerf), c='blue', markeredgecolor='lightblue')
    plt.ylabel("Portfolio Value")
    plt.xlabel("Months")
    plt.title("Simulated Portfolio Value")
    return fig
    
    
