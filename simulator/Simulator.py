# -*- coding: utf-8 -*-
"""
Created on Wed Jun 23 17:05:41 2021

@author: LTA_LEONGH
@brief: This class performs the simulation and portfolio optimization 
based on a chosen portfolio allocation and available asset classes on the 
stock exchange
"""

import pandas as pd 
import math
import numpy as np 
import scipy.optimize as sco
import scipy.stats as scs

# Import python classes created
from Portfolio import Portfolio 
from Exchange import Exchange

########## Helper functions here ############################

# calculate variance of portfolio for given set of weights    
def calc_variance(weights, cov):
    """
    Function that calculates portfolio variance using assigned weights for each
    asset and variance matrix.
    
    Expected portfolio variance =  (Weights.T * CovMatrix* Weights)
    
    Parameters:
        weights (2D numpy vector): Weight vector assigned to assets.
            
        cov (2D numpy matrix): Covariance matrix of assets in portfolio.
        
    Returns: 
        float: Portfolio variance.
    """
    
    #print('Flatten weights:')
    #print(weights.flatten())
    
    #print('Covariance matrix of assets:')
    #print(cov)
    
    #Flatten the weight vector to 1d
    var = np.dot(weights.flatten(), np.matmul(cov, weights).flatten()) + 0.0000001 #adding a small value to ensure this does not result in 0
    return var

# Calculate -ve sharpe ratio of portfolio for given params
def calc_neg_sharpe(weights, ar, cov, rf): 
    """
    Function that calculates the negative sharpe ratio of a portfolio.
    
    Parameters:
        weights (numpy array): Weight vector assigned to assets.
            
        ar (numpy array): Arithmetic return of assets in portfolio.
            
        rf (float): Risk free rate of an identified risk free asset.
        
        cov (2D numpy matrix): Covariance matrix of assets in portfolio.
    
    Returns: 
        float: Negative sharpe ratio of portfolio.
    """
    ret = np.dot(weights, ar)
    std = np.sqrt(calc_variance(weights, cov))
    sharpe = (ret - rf)/std
    return -sharpe
    
# def calculate sharpe ratio for given params
def calc_sharpe(ar, rf, sd): 
    """Function that calculates sharpe ratio as defined by:
    (Portfolio returns - Risk free rate)/standard deviation of portfolio excess return
    
    Parameters:            
        ar (float): Arithmetic return value of portfolio.
            
        rf (float): Risk free rate of an identified risk free asset.
        
        std (float): standard deviation of portfolio return.
        
    Returns: 
        float: Sharpe ratio
    """
    sharpe = (ar - rf)/sd
    return sharpe

def calc_var(weights, ar, cov): 
    """Function that calculates the portfolio value at risk for given weights
    at 95% confidence.
    
    Parameters:            
        weights (numpy array): Weight vector assigned to assets.
        
        ar (numpy array): Arithmetic return value of assets in portfolio.
        
        cov (2D numpy matrix): Covariance matrix of assets in portfolio.
    
    Returns:
        float: Absolute value of portfolio variance
    """
    
    #Calculate the portfolio arithmetic return and standard deviation
    ar = np.dot(weights, ar)
    
    #print(f"Calculated ar: {ar}")
    std = np.sqrt(calc_variance(weights, cov))
    
    #Take the 95% confidence value of VAR
    var = ar - scs.norm.ppf(0.95)*std
    var = abs(var)
    return var

def calc_neg_mar(weights, ar):
    """Function that calculates the negative returns.
    Minimising the negative later is the equivalent to maximising the positive
    
    Parameters:            
        weights (numpy array): Weight vector assigned to assets.
        
        ar (numpy array): Arithmetic return value of assets in portfolio.
    
    Returns:
        float: Value of portfolio returns with negative sign
    """
    ret = np.dot(weights, ar)*(-1)
    return ret
    
############ Main simulator class #####################
class Simulator: 
    """Simulator class that encompasses various methods in executing Monte Carlo
    simulation on defined portfolio of assets with consideration of rebalancing
    and withdrawals in periodic interval.
    """
    def __init__(self,filename): 
        self.resetSimParams()
        self.initSimParams(filename)
        
    def initSimParams(self, filename):
        """Function that reads in simulator parameters via a file, checks the parameter
        and also stores the withdrawal parameters.
        """
        self.readSimParams(filename)
        self.checkParams()
        self.readWithdrawalParams(filename)
        
    def readSimParams(self, filename): 
        """Function that reads in a given portfolio.csv file's 'Parameters' sheetname
        into a python dataframe and stores it as a class variable, together with
        the values on the following:
            - Initial Amt
            - Years
            - Withdrawal Freq
            - Rebalance Freq
            - Withdrawal Mode
            - Iterations
            - VAR
            - Constraints toggle (Determines optimization using asset type, 
            asset class or both)
        
        Parameters: 
            filename (string): Path to csv/excel file.
        """
        
        print("Reading simulator Parameters")
        #Read in parameters sheet and extract necessary information.
        params = pd.read_excel(filename, sheetname="Parameters", header=0, 
                       index_col=0)
        self.params_ = params
        self.init_amt_ = float(params.loc["Initial Amt"])
        self.duration_ = int(params.loc["Years"]*12) # Duration in months
        self.withdrawal_freq_ = int(params.loc["Withdrawal Freq"])
        self.withdrawal_mode_ = int(params.loc["Withdrawal Mode"])
        self.rebalance_freq_ = int(params.loc["Rebalance Freq"])
        self.N_iter_ = int(params.loc["Iterations"])
        
        #Newly added
        self.var_ = float(params.loc["VAR"])
        self.toggle_ = int(params.loc["Toggle"])
        
    def readAssetType(self, filename): 
        """
        Function that reads in a given portfolio.csv file's 'Withdrawals' 
        sheetname and checks the validity on number of withdrawals entries.
        between stated and calculated number of withdrawals
        
        1: Indicates quarterly withdrawal (n = 3 mths)
        2: Indicates semi-annual withdrawal (n = 6 mths)
        3: Indicates annual withdrawal (n = 12 mths) 
        
        Parameters:
            filename (string): Path to csv/excel file.
        """
        withdrawals = pd.read_excel(filename, sheetname="Withdrawals", header=0, 
                                    index_col=0)
        
        if(self.withdrawal_freq_ == 1): 
            n = 3
        elif(self.withdrawal_freq_ == 2): 
            n = 6
        else: 
            n = 12
        
        # Define number of withdrawals as number of years/frequency of 
        # withdrawal in mths
        n_withdrawals = math.floor(self.duration_/n)
        
        # Sanity check on the specified number of withdrawal times to match with 
        # calculated withdrawals
        if(len(withdrawals) != n_withdrawals): 
            string = "Simulator: Simulation expected " + str(n_withdrawals) + " withdrawals instead of " + str(len(withdrawals))
            raise Exception(string)
    
        self.withdrawals_ = withdrawals
        
    def readWithdrawalParams(self, filename): 
        """
        Function that reads in a given portfolio.csv file's 'Withdrawals' 
        sheetname and checks the validity on number of withdrawals entries.
        between stated and calculated number of withdrawals
        
        1: Indicates quarterly withdrawal (n = 3 mths)
        2: Indicates semi-annual withdrawal (n = 6 mths)
        3: Indicates annual withdrawal (n = 12 mths) 
        
        Parameters:
            filename (string): Path to csv/excel file.
        """
        
        print("Checking withdrawal parameters")
        withdrawals = pd.read_excel(filename, sheetname="Withdrawals", header=0, 
                                    index_col=0)
        
        if(self.withdrawal_freq_ == 1): 
            n = 3
        elif(self.withdrawal_freq_ == 2): 
            n = 6
        else: 
            n = 12
        
        # Define number of withdrawals as number of years/frequency of 
        # withdrawal in mths
        n_withdrawals = math.floor(self.duration_/n)
        
        # Sanity check on the specified number of withdrawal times to match with 
        # calculated withdrawals
        if(len(withdrawals) != n_withdrawals): 
            string = "Simulator: Simulation expected " + str(n_withdrawals) + " withdrawals instead of " + str(len(withdrawals))
            raise Exception(string)
    
        self.withdrawals_ = withdrawals
            
    def initSim(self, portfolio, exchange, riskFreeAssetClassName): 
        """Function that assigns instantiated portfolio and exchange class
        instances into Simulator class variables where assets in portfolio are
        checked against assets listed in asset.csv for validity.
        
        Example: 
        -------
            exchange = Exchange("Asset Data.xlsx")
            portfolio = Portfolio("Portfolio.xlsx", exchange)
            sim.initSim(portfolio, exchange)
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information from portfolio.csv.
            
            exchange (class instance): Python class instance storing Exchange 
            information from asset.csv.
            
            riskFreeAssetClassName (string) : Name of risk free asset
        """
        
        print
        self.portfolio_ = portfolio 
        self.exchange_ = exchange 
        
        # Overwrite the portfolio constraint toggle variable with set toggle.
        #self.portfolio_.toggle_ = self.toggle_
        
        # Set Risk free variables via setRiskFree function
        self.setRiskFree(riskFreeAssetClassName)
        
        #Modified. Checks depends on self.constraints_toggle_
        self.portfolio_.checkPortfolio(self.exchange_)
        
        
        # Added new simulator variables via functions to calculate theroetical
        # AR and volatitlity of given portfolio.
        self.calculatePortfolioAR()
        self.calculatePortfolioVol()
        
        print(f"Portfolio AR: {self.portfolioAR_}, Risk Free AR: {self.riskFreeAR_},\
              Volatilities: {self.portfolioVol_}")
        
        # Calculate theoretical sharpe ratio and VAR using
        # public function defined above.
        self.portfolioSharpe_ = calc_sharpe(self.portfolioAR_, self.riskFreeAR_, 
                                        self.portfolioVol_)
        
        print(self.portfolio_.weights_)
        
        self.portfolioVAR_ = self.portfolioAR_- scs.norm.ppf(0.95)*self.portfolioVol_
        
        
        
    # Check validity of parameters
    def checkParams(self): 
        """Function that checks the validity of entries of 
         - withdrawal frequency
         - withdrawal mode
         - rebalancing frequency
         - VAR value 
         - Toggle setting
         in the provided excel file.
        
        Raises: 
            ValueError: If any values for the entries exceed allowable range.
        """
        
        print("Checking parameters")
        if((int(self.withdrawal_freq_) <= 0) or (int(self.withdrawal_freq_) > 3)): 
            raise ValueError("Portfolio: invalid value for Withdrawal Freq")
            
        if((int(self.withdrawal_mode_) <= 0) or (int(self.withdrawal_mode_) > 2)):
            raise ValueError("Portfolio: invalid value for Withdrawal Mode")
                            
        if((int(self.rebalance_freq_) <= 0) or (int(self.rebalance_freq_) > 3)): 
            raise ValueError("Portfolio: invalid value for Rebalance Freq")
        
        #Added Checks for VAR to ensure value is between 0 and 1
        if((self.var_ < 0) or (self.var_ > 1)): 
            raise ValueError("Portfolio: Invalid VAR value. Must be within 0\
                             and 1")
            
        if((int(self.toggle_) < 1) or (int(self.toggle_) > 3)): 
            raise ValueError("Portfolio: Invalid VAR value. Must be either \
                             1,2,3" )
    
    def isSimReady(self): 
        """Function that checks if necessary inputs are provided for simulation to
        occur.
        
        Returns: 
            bool: Status on the readiness of simulation. False if either no portfolio,
            exchange, risk free asset, withdrawal amount or VAR percentage 
            had no entry.
        
        """
        if(self.params_ is None):
            print("Simulator: No parameters read")
            return False
            
        if (self.portfolio_ is None): 
            print("Simulator: No portfolio initialized")
            return False
            
        if(self.exchange_ is None): 
            print("Simulator: No stock exchange given")
            return False
            
        if(self.riskFree_ is None): 
            print("Simulator: No risk-free asset chosen")
            return False
        
        if(self.withdrawals_ is None): 
            print("Simulator: No withdrawal amount provided")
            return False
        
        #Added checks to VAR value entry
        if(self.var_ is None): 
            print("Simulator: No VAR value provided")
            return False
        
        if(self.toggle_ is None): 
            print("Simulator: No VAR value provided")
            return False
        return True
    
    # Reset all simulation params
    def resetSimParams(self): 
        """Function reset all simulator class variable instances to None value.
        Triggered when simulator class is instantiated.
        """
        self.portfolio_ = None 
        self.exchange_ = None 
        self.params_ = None
        self.riskFree_ = None
        self.riskFreeAR_ = None # Added
        self.met_= None
        self.withdrawals_ = None
        self.portfolioCumAmt_ = None
        self.portfolioChange_ = None
        self.var_ = None # Added
        self.toggle_ = None # Added
        
    # Select asset from exchange to be considered risk free.
    def setRiskFree(self, assetName): 
        """Function that sets the asset name given as an risk free asset to 
        facilitate sharpe ratio calculation, and also the AR of the risk free 
        asset.
        
        Parameters:
            assetName (string): Name of an asset of interest.
        Raises:
            Exception: When given asset name does not exist in exchange object
        """
        if(not self.exchange_.isStockonExchange(assetName)): 
            raise Exception("Simulator: Chosen risk-free asset not found on exchange")
        else: 
            print("Setting risk free asset details")
            self.riskFree_ = assetName
            self.riskFreeAR_ = self.exchange_.getAR(assetName)

    ################# Portfolio optimization functions here #################
    
    def calcEfficientFrontier(self, N): 
        """Plot points for efficient frontier based on number of iterations 
        specified by calculating the weights and metrics (returns, volatility,
        sharpe in columns)
        
        Parameters:
            N (int): Number of iterations to use in plotting efficient frontier 
        
        Returns:
            met (numpy array) : metrics(returns, volatility and sharpe )
            for each portfolio composition.
            
            weights (numpy array): corresponding portfolio weights for each 
            portfolio.
        """
        if(not self.isSimReady()): 
            print("Simulator: Simulation parameters not ready")
            return 
        
        # Array to store returns, volatility and sharpe in columns (respective order)
        met = np.zeros((N, 3))
        
        # Array to store portfolio weight allocation 
        weights = np.random.random((N, self.portfolio_.getNAssets()))
        s_row = weights.sum(axis=1) #Column wise sum
        
        #Do a proportional calculation for each iteration
        for i in range(N): 
            weights[i, :] = weights[i, :]/s_row[i]
        del s_row
        
        
        #fill in the met array
        # Get monthly returns of portfolio assets and multiply the weights
        #to get expected returns
        returns = self.portfolio_.getARMonth()
        met[:, 0] = np.ravel(np.matmul(weights, returns))
        del returns
        
        # Get volatility of portfolio 
        cov = self.portfolio_.getCovMat()
        for i in range(N):
            var = np.matmul(weights[i, :], np.matmul(cov, np.transpose(weights[i, :])))
            met[i, 1] = np.sqrt(var)
        
        # Get sharpe matrix 
        rf = self.exchange_.getARMonth(self.riskFree_)
        for i in range(N):
            met[i, 2] = (met[i,0] - rf)/met[i, 1]
            
        return met, weights
    
    
    def calculatePortfolioVol(self):
        """Function that calculates the theoretical volatility value for 
        a given portfolio.
        """

        weights = self.portfolio_.weights_
        print("weights:")
        print(weights)
        cov = self.portfolio_.getCovMat()
        
        print("cov matrix:")
        print(cov)
        self.portfolioVol_ = calc_variance(weights,cov) ** 0.5
        return None
    
    def calculatePortfolioAR(self):
        """Function that calculates the theoretical AR value for 
        a given portfolio.
        
        """
        weights = self.portfolio_.weights_
        mean_ar = self.portfolio_.getAR()

        self.portfolioAR_ = np.dot(weights.T,mean_ar).item()
        return None
    
    def findOptimalPortfolio(self, mode='mvo'):
        """ Optimize portfolio based on portfolio objective. Optimization here 
        uses the provided annual return values.
        
        Reference:https://realpython.com/python-scipy-cluster-optimize/#minimizing-a-function-with-one-variable
        
        Parameters: 
            mode (string): Mode of optimization, defaults to 'mvo'.
                'mvo' - minimum variance optimization (default)
                'ms' - maximum sharpe ratio optimization objective 
                'var' - minimize 95% VAR 
                'mar' - maximise arithmetic returns subject to less than 5% VAR
        Returns:
            met (numpy array): corresponding portfolio metrics for given 
            optimization objective.
            
            weights (numpy array): corresponding portfolio weights for given 
            optimization objective.
        """
        if(not self.isSimReady()): 
            raise Exception("Simulator: simulator not ready")
            
        # Get number of assets used. 
        # For all cases, we will optimize using asset classes 
        # which the number of asset classes will depend on the toggle
        # parameter. Case 1 and 3, N will be the specified asset classes in
        # excel file. Case 2, N will be all asset classes listed in asset.csv
        
        N = self.portfolio_.getNAssets()
        
        #print(f"Working with {N} asset classes")
        
        
        #Get portfolio arithmetic return, covariance matrix and exchange's risk free value
        mean_ar = self.portfolio_.getAR()
        cov = self.portfolio_.getCovMat()
        rf = self.riskFreeAR_
        
        #Define all constraints(standard inequality/equality form: all input 
        #terms on the left > 0 )
        
        #Sum of Weights must be 1 as equality constraint
        constraints_weights = ({'type':'eq', 'fun': lambda x: np.sum(x)-1})
        
        #VAR constraints. Modified from fixed 0.05 to variable input
        constraints_var = ({'type':'ineq', 'fun': lambda x: (-1)*calc_var(x,mean_ar,cov)+self.var_}) #multiplying by -1 to get less than inequality

        #Constraints on min/max weights defined in portfolio.csv file
        constraints_minweights = ({'type':'ineq', 'fun': lambda x: x - np.transpose(self.portfolio_.minWeights_)[0]})
        constraints_maxweights = ({'type':'ineq', 'fun': lambda x: np.transpose(self.portfolio_.maxWeights_)[0] - x})
        
        #Define bounds for weights between 0 and 1 inclusive
        bounds = (0.0, 1.0)
        bounds = tuple(bounds for i in range(N))
        # setting bounds based on the maximum and minimum of the weights set
        #  bounds = tuple((self.portfolio_.minWeights_[i][0], self.portfolio_.maxWeights_[i][0]) for i in range(N))
        met = np.zeros((4,1))            
        
        # Min variance optimisation
        if(mode=='mvo'):
            args=(cov)
            result = sco.minimize(calc_variance, np.zeros((N,1))/N, 
                                  args=args, method='SLSQP', bounds=bounds,
                                  constraints=[constraints_weights, constraints_minweights, constraints_maxweights])
        
        # Minimize negative sharpe ratio == max sharpe ratio
        elif(mode=='ms'):
            args = (mean_ar, cov, rf)
            result = sco.minimize(calc_neg_sharpe, np.zeros((N, 1))/N, 
                                  args=args, method='SLSQP', bounds=bounds, 
                                  constraints=[constraints_weights, constraints_minweights, constraints_maxweights])
            
        # Minimizing value at risk at 95% confidence
        elif(mode == 'var'): 
            args = (mean_ar, cov)
            result = sco.minimize(calc_var, np.zeros((N,1))/N,
                                  args=args, method='SLSQP', bounds=bounds,
                                  constraints=[constraints_weights, constraints_var, constraints_minweights, constraints_maxweights])            
        
        
        #minimize negative arithmetic returns subject to defined VAR,    
        elif(mode == 'mar'):
            args = (mean_ar)
            result = sco.minimize(calc_neg_mar, np.zeros((N,1))/N,
                                  args=args, method = 'SLSQP', bounds=bounds,
                                  constraints=[constraints_weights, constraints_var, constraints_minweights, constraints_maxweights])
        else: 
            raise ValueError("Simulation: no such keyword in mode")
        
        weights  = result.x #Get weights vector
        met[0] = np.dot(weights, mean_ar) #mean arithmetic return
        met[1] = np.sqrt(calc_variance(weights, cov)) #volatility
        met[2] = -calc_neg_sharpe(weights, mean_ar, cov, rf) #sharpe
        met[3] = -calc_var(weights, mean_ar, cov) #value at risk

        return weights, met
        
    ############## Monte Carlo simulation functions #################    
    def simulateMC(self, portfolio, initWeights): 
        """Simulate random behavior for N different portfolios with given starting
        set of weights and initial portfolio amount when given number of assigned 
        weights matches the number of assets in portfolio considered.
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information.
            
            initWeights (numpy array): Initial portfolio weights for MC simulation.
            
        TODO: should make this set of functions generic and separate simulator from portfolio
        """
        if(not self.isSimReady()): 
            print("Simulation is not ready")
            
        #Deduce number of assets via given weights array
        N_assets = initWeights.shape[0]
        
        
        #Check weights shape passed (should be 1d vector)
        if(not portfolio.checkWeightShape(initWeights)): 
            raise ValueError("Simulator: shape of initialized weights does not match portfolio")
        
        #Generate a 3d matrix , with iterations X duration+1 X #assets to store
        #cumulative amount
        portfolioCumAmt = np.zeros((self.N_iter_, self.duration_+1, N_assets))
        
        #Generate a 2d matrix capturing the portfolio change for each iteration
        # over timeL iteration X duration
        portfolioChange = np.zeros((self.N_iter_, self.duration_))
        
        # Iterate through the defined iteration by calling simulateSinglePortfolio
        # 
        for i in range(self.N_iter_): 
            
            #Print out every 1000 steps of iteration
            if(i%1000 == 0): 
                print(f"Iteration: {i}/{self.N_iter_ - 1}")
            
            if i==self.N_iter_-1:
                print(f"Iteration: {i}/{self.N_iter_ - 1}")
                
            #Calls the simulateSinglePortolio function below which returns
            #cumulative portfolio value, and change.
            singleP, singleC = self.simulateSinglePortfolio(self.duration_, portfolio, self.init_amt_, initWeights)
            
            #print(f"Iteration {i}: PortfolioValue = {singleP}, PortfolioChange = {singleC}")
            portfolioCumAmt[i, :, :] = np.reshape(singleP, (1, singleP.shape[0], singleP.shape[1]))
            #print(f"Portfolio cumulative amount for iteration {i}: {portfolioCumAmt[i,:,:]}")
            
            #Reshape the change value in portfolio value(column vector) into row vector
            portfolioChange[i, :] = np.reshape(singleC, (1, singleC.shape[0]))

            del singleP, singleC
            
        self.portfolioCumAmt_ = portfolioCumAmt
        self.portfolioChange_ = portfolioChange
        del portfolioCumAmt, portfolioChange
        
        return None
        
    def simulateSinglePortfolio(self, N_steps, portfolio, initAmt, initWeights): 
        """Simulate random behavior for single portfolio with 
        withdrawal considered before rebalancing. simulation starts in time step 0 (days,mths,year), and 
        ends at the end of N_steps.
        
        Parameters:
            N_steps (int): duration of simulation
            portfolio (class instance): Python class instance storing Portfolio 
            information.
            initAmt (float): inital amount for simulation
            initWeights (numpy array): Initial portfolio weights for MC simulation.
                
        Returns:
            portfolioCumAmt (2D numpy matrix): value of each portfolio asset 
            through the duration of simulation for a particular simulation 
            process.
            
            portfolioChange (numpy array): percentage change(in decimals) in 
            portfolio value through all timesteps (monthly basis).
            
        """
        N_assets = initWeights.shape[0]
        
        #Numpy array with #assets by simultation time steps + 1. +1 to facilitate 
        #any potential withdrawal or rebalancing occuring at the end of N_steps
        portfolioCumAmt = np.zeros((N_assets, N_steps+1))
        
        #Calculate asset values in portfolio using weights* asset value
        portfolioAmt = initWeights * initAmt
        
        #print(f"Vector of portfolio value amount {portfolioAmt}")
        portfolioChange = np.zeros((N_steps,1))
        for i in range(N_steps+1): 
            
            #print(f"At duration {i}: Portfolio amount = {portfolioAmt}")
            portfolioCumAmt[:, i] = portfolioAmt.flatten()
            portfolioAmt = self.step(portfolio, portfolioAmt)
            
            # withdraw funds 
            if(self.isWithdrawalTime(i)): 
                portfolioAmt = self.executeWithdrawal(portfolioAmt, i)
                
            # rebalance portfolio after withdrawal and recalculate
            if(self.isRebalanceTime(i)): 
                portfolioAmt = self.executeRebalance(portfolioAmt.sum(), initWeights)
                
            # calculate change in portfolio amt indexed on previous time step's portfolio value (as a ratio new value/old value)
            if(i>0): 
                portfolioChange[i-1] = portfolioCumAmt[:, i].sum()/portfolioCumAmt[:, i-1].sum()
                
        # Transpose the value of portfolio cumulative amount with row being #
        # iteration number and columns being asset values (row by asset matrix)
        portfolioCumAmt = np.transpose(portfolioCumAmt)
        return portfolioCumAmt, portfolioChange
    
    def step(self, portfolio, portfolioAmt):
        """Function for single simulation portfolio step to generate randomized
        aritmethic monthly returns for portfolio of assets considered.
        
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information.
            
            portfolioAmt (numpy array): An array storing assets value in portfolio
            
        Returns:
            numpy array: New portfolio asset value after generating random AR 
            dependent on existing arithmetic returns and lower triangle matrix
            obtained from Cholesky decomposition of assets' returns covariance
            matrix.
            
        Raises:
            ValueError: When values of portfolio does not match the number of 
            portfolio.
        """
        
        #Check number of assets and compare with portfolio amount array length
        N = portfolio.getNAssets()
        if(portfolioAmt.shape != (N, 1)): 
            raise ValueError("Simulator: Portfolio values do not match given portfolio")
            
        # Generate a random arithmetic return (month). Add 1 to value for 
        # multiplying the amount
        randGain = portfolio.getRandomARMonthIndiv() + np.ones((N,1))
        newAmt = np.multiply(portfolioAmt, randGain)
        return newAmt        
    
    def executeWithdrawal(self, portfolioAmt, i):   
        """ Function to execute withdrawal from portfolio 
        and return the resulting portfolio amt (by absolute amt)
        
        Parameters:
            portfolioAmt (numpy array): An array storing assets value in portfolio.
            
            i (int): Time step 
            
        Returns:
            portfolioAmt - withdrawal (float): Remainder portfolio value
            
        Raises:
            Exception: Invalid withdrawal_mode specified.
        """
        
        #Case for yearly withdrawal (12mths intervals)
        if(self.withdrawal_freq_ == 3): 
            w = 12
        #Case for half-yearly withdrawal (6mths intervals)
        elif(self.withdrawal_freq_ == 2):
            w = 6
        # Default Case for quarterly withdrawal(mode 1:3mths intervals)
        else:
            w = 3        
        
        idx = math.floor(i/w)-1 
        # Return the portfolio value directly if the case of first 
        # withdrawal timing is not yet
        if(idx < 0): 
            return portfolioAmt
        
        # For quarterly withdrawals, calculate the withdrawal value based on'
        # weights assigned to each assets, obtained by calculating the proportion)
        # of each asset relative to total portfolio value. Deduct subsequently
        # from portfolio value(portfolioAmt) to obtain the remaining portfolio
        # value
        if(self.withdrawal_mode_ == 1): 
            withdrawalAmt = float(self.withdrawals_.iloc[idx])
            weights = portfolioAmt/np.sum(portfolioAmt)
            withdrawal = weights * withdrawalAmt
            return portfolioAmt - withdrawal
        else: 
            raise Exception("Simulator: Percentage withdrawal feature currently not available")
    

    def executeRebalance(self, portfolioTotal, desWeights): 
        """Function to execute portfolio rebalancing and returns rebalanced portfolio
        value.
        
        Parameters:
            portfolioTotal (float): Current portfolio value.
            
            desWeights (numpy array): Designated/derived weights for the asset.
            
        Returns:
            portfolioAmt (numpy array): Value of portfolio upon rebalancing.
        """
        portfolioAmt = portfolioTotal * desWeights
        return portfolioAmt


    def isRebalanceTime(self, N_step): 
        """Function that checks if portfolio rebalancing is needed at the time
        point in simulation.
        
        Parameters:
            N_step (int): Time step in simulation.
        
        Returns:
            bool: Indication of the need for portfolio rebalancing at particular 
            time step in simulation process.
        Raises:
            ValueError: if invalid rebalancing frequency option is provided.
        """
        if(self.rebalance_freq_ == 3):
            w = 12
        elif(self.rebalance_freq_ == 2): 
            w = 6
        elif(self.rebalance_freq_ == 1): 
            w = 3
        else: 
            raise ValueError("Simulator: unknown value for rebalance frequency")
        if(N_step%w == 0): 
            return True
        else: 
            return False

    def isWithdrawalTime(self, N_step): 
        """Function that checks if portfolio value withdrawal is needed at the time
        step in simulation process.
        
        Parameters:
            N_step (int): Time step in simulation.
        
        Returns:
            bool: Indication of the need for withdrawal from
            portfolio at particular time step in simulation process.
            
        Raises:
            ValueError: if invalid withdrawal frequency option is provided.
        """
        if(self.withdrawal_freq_ == 3): 
            w = 12
        elif(self.withdrawal_freq_ == 2):
            w = 6
        elif(self.withdrawal_freq_ == 1):
            w = 3
        else: 
            raise ValueError("Simulator: Unknown value for withdrawal frequency")
        if(N_step%w == 0): 
            return True
        else: 
            return False
    
    #############################################################    
    # Portfolio evaluation of Monte Carlo simulation results #

    def normalizePortfolioReturn(self, portfolioCumAmt): 
        """Function that calculates the normalized portfolio return, indexing
        on initial investment portfolio value. Function is called by perfSnapShot,
        and quantileSnapShot functions
        
        Parameters:
            portfolioCumAmt (3D numpy array): 3D Matrix containing cumulative 
            asset values in a portfolio. (Iteration by duration by assets matrix)
        
        Returns:
            2D numpy matrix: Total portfolio value indexed on initial portfolio
            amount. Shape is of number of MC iterations by months simulated matrix.
        """
        
        # Get the total portfolio value by summing via the last axis at the first
        # time step (i.e your initial investment portfolio),
        # since it is of iteration by duration by assets matrix, result is a 
        # value
        portfolio_sum = np.sum(portfolioCumAmt[0, 0, :])
        
        
        portfolioCumAmt /= portfolio_sum
        
        #print(f"Normalized portfolio return: {portfolioCumAmt}")
        #print(f"Total portfolio value: {np.sum(portfolioCumAmt, axis=2)}, shape: {np.sum(portfolioCumAmt, axis=2).shape}")
        return np.sum(portfolioCumAmt, axis=2)
    
    
    def calculateMeanAR(self, portfolioVal, i): 
        """Calculate portfolio annualized mean arithmetic return at given time
        across MC simulations.
        
        Parameters:
            portfolioVal: Portfolio cumulative value at time step i
            
            i (int): time step 
        
        Returns:
            float: mean arithmetic return (annualized) at time step i
        """
        meanVal = np.mean(portfolioVal)
        meanAR = (np.exp(np.log(meanVal)/float(i)))**12.0 - 1.0
        return meanAR
        
    def calculateVolatility(self, portfolio, portfolioValBD):
        """Function calculates annualized portfolio volatility at given time
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information.
            
            portfolioValBD (numpy matrix): Matrix capturing the 
            cumulative portfolio value across various MC iterations at 
            particular time step i.
        
        
        Returns:
            sd: Volatility/standard deviation of portfolio at particular time
            step i.
        
        """
        #Calculate mean value of each assets of across all simulation
        vol = np.mean(portfolioValBD, axis=0)
        
        #Calculate the average contribution of each asset
        weights = vol/np.sum(vol)
        
        #Calculate volatility of portfilio using calc_variance function
        sd = np.sqrt(calc_variance(weights, portfolio.getCovMat()))
        return sd
    

    def calcVAR95(self, portfolioChange):
        """Function that calculates the 95th percentile of the 
        portfolio value change index using portfolioChange array.
        
        Parameters:
            portfolioChange (numpy array): Array of portfolio value change index
            obtained at time step i via self.portfolioChange_[:, i-1].
                
        Returns:
            float: 95th percentile of portfolio variance.
        """
        AR = portfolioChange.flatten()
        val = np.percentile(AR, 5.0)
        return val**12.0 - 1.0
        
    def quantileSnapshot(self, i): 
        """Function that calculate quantile distribution of portfolio.
        
        Parameters:                
            i (int): time step. 
        
        Returns:
            metrics (numpy array): An array containing above specified metrics
            values.
        """
        
        # Check for simulation related arrays
        self.checkSimResult()
        
        # Sanity check of time step i
        if((i < 0) or (i >= self.portfolioCumAmt_.shape[1])):
            raise ValueError("Simulator: invalid timestep value given")
            
        # Get normalized portfolio returns(2D array) using portfolio cumulative 
        # amount.
        portfolioCumVal = self.normalizePortfolioReturn(self.portfolioCumAmt_)
        
        # Extract the normalized cumulative values of portfolio at time step i
        # and reshape it to a row vector.
        currDist = np.reshape(portfolioCumVal[:, i], (portfolioCumVal.shape[0], 1))
        
        # Get 11 percentile values from the normalized cumulative values of portfolio
        # from the MC iterations
        return np.percentile(currDist, np.linspace(0, 100, 11))       
        
    def perfSnapshot(self, portfolio, i): 
        """Function that calculates the performance of portfolio at time step i,
        based on the metrics:
        1. mean AR (annualized)
        2. volatility (annualized)
        3. Sharpe ratio
        4. 5% VAR limit (95th percentile of Portfolio value change index across 
        time steps)
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information.
                
            i (int): time step.
        
        Returns:
            metrics (numpy array): An array containing above specified metrics
            values.
        """
        
        #Check for simulation related arrays
        self.checkSimResult()
        
        #Sanity check for time step i
        if((i < 0) or (i >= self.portfolioCumAmt_.shape[1])):
            raise ValueError("Simulator: invalid timestep value given")
        
        #Get normalized portfolio return 
        portfolioCumVal = self.normalizePortfolioReturn(self.portfolioCumAmt_)
        
        # Get the normalized portfolio cumulative value across simulations
        # and reshape it into a columnar array capturing the info for time step
        # i.
        currDist = np.reshape(portfolioCumVal[:, i], (portfolioCumVal.shape[0], 1))
        
        # Get the change in portfolio value index value at time step i(i-1 entry)
        currChange = self.portfolioChange_[:, i-1]
        
        #print(f"Cum value: {portfolioCumVal}, current distribution: {currDist}, current change: {currChange}")
       
        #Calculate the 4 required metrics for specific time step i
        metrics = np.zeros((4,1))
        
        #Calculate mean arithemtic return
        metrics[0] = self.calculateMeanAR(currDist, i)
        
        #Get volatility of portfolio for specific time step i
        metrics[1] = self.calculateVolatility(portfolio, np.reshape(self.portfolioCumAmt_[:, i, :], 
               (self.portfolioCumAmt_.shape[0], self.portfolioCumAmt_.shape[2])))
        metrics[2] = calc_sharpe(metrics[0], self.exchange_.getAR(self.riskFree_) , metrics[1])
        metrics[3] = self.calcVAR95(currChange)
        return metrics
 
    """
    TODO @mode score - returns the confidence interval of given annual return 
    """    
    def confSnapshot(self, i, score, mode='conf'): 
        """This function returns the confidence interval bounds
        (100%- score, 100%) of a portfolio value gain/loss
        at given time point i. Executed when evalConf function is called.
        
        Parameters:
            i (int): time step.
            score: Statistical significance level in % that defines
            the lower bound of confidence interval.
            mode: Defaults to 'conf' if unspecified.
        
        Returns:
            For mode == 'conf':
                lower (float): Portfolio's annualized value change based on lower 
                bound of CI adjusted from monthly change to yearly change.
                                
                upper (float): Portfolio's annualized value change based on 100% 
                bound of CI adjusted.
            
        Raises:
            ValueError: when mode parameter provided is invalid.
        """
        
        #Check for simulation related arrays
        self.checkSimResult() 

        portfolioCumVal = self.normalizePortfolioReturn(self.portfolioCumAmt_)
        currDist = np.reshape(portfolioCumVal[:, i], (portfolioCumVal.shape[0], 1))
        
        # Flatten the 1D numpy vector of portfolio change to facilitate percentile
        # calculation. Note that the values in portfolio change are month-to-month
        # based
        currChange = self.portfolioChange_[:, i-1].flatten()
        if(mode == 'conf'): 
            lower = np.percentile(currChange, np.round(100-score))
            upper = np.percentile(currChange, 100) # 100th-percentile of currChange
            
            # Adjust for yearly returns from monthly change for both bounds
            return lower**12.0 - 1.0, upper**12.0 - 1.0           
        elif(mode == 'val'): 
            pass
            #val = score
            
            #Calculates percentile rank of score relative to a list of portfolio values
            #generated across multiple MC iterations
            #conf = 1.0 - scs.percentileofscore(currDist, val)/100.0
            #return conf
        else:
            raise ValueError("Simulator: Invalid keyword argument for mode")
    

    def evalPortfolio(self, portfolio): 
        """Function that calls perfSnapshot function that returns the four
        final performance metrics of portfolio considered at the end of duration
        
        Parameters:
            portfolio (class instance): Python class instance storing Portfolio 
            information.
            
        Returns:
            function: perfSnapshot function that returns four portfolio related
            metrics.
        """
        
        #Check for simulation related arrays
        self.checkSimResult()
        
        # Take the last time step of simulation
        N = self.portfolioCumAmt_.shape[1]-1 
        return self.perfSnapshot(portfolio, N)
      

    def evalFinalQuantiles(self): 
        """Function returns the final quantile metrics of portfolio.
        
        Returns:
            function: quantileSnapshot function that returns the lower/upper bound
            of portfolio gain/loss values.
        
        
        """
        #Check for simulation related arrays
        self.checkSimResult()
        
        # Take the last time step of simulation
        N = self.portfolioCumAmt_.shape[1]-1
        return self.quantileSnapshot(N)
    

    def evalConf(self, score, mode='conf'): 
        """Function returns the confidence interval of portfolio value gain 
        or loss
        
        Parameters:
            score (float): Statistical significance level in % that defines
            the lower bound of confidence interval.
            
            mode (string) : Defaults to 'conf' if unspecified.
        
        Returns:
            function: confSnapshot function that returns the lower/upper bound
            of portfolio gain/loss values.
            
        """
        
        #Check for simulation related arrays
        self.checkSimResult()
        # Take the last time step of simulation
        N = self.portfolioCumAmt_.shape[1]-1 
        return self.confSnapshot(N, score, mode)
    
    def getPortfolioCumAmt(self): 
        """Getter function in retrieving cumulative value of portfolio upon
        confirming the existence of such result.
        
        Returns:
            numpy array: Cumulative value of portfolio over time.
        """
        
        #Check for simulation related arrays
        self.checkSimResult()
        return self.portfolioCumAmt_
    

    def checkSimResult(self): 
        """Function to check if simulated result exists.
        
        Raises:
            Exception: When there is no MC simulated results stored
        """
        if(self.portfolioCumAmt_ is None or self.portfolioChange_ is None): 
            raise Exception("Simulation: No MC simulation results stored")
    
