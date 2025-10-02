# -*- coding: utf-8 -*-
"""
Created on Wed Jun 23 17:03:36 2021

@author: LTA_LEONGH
@brief: this class contains the information in a portfolio and 
builds the necessary parameters required for simulation and optimization 
using MVO
"""

import pandas as pd 
import numpy as np 
import math
#from Asset import Asset
#from Exchange import Exchange

# calculate variance of portfolio for given set of weights    
def calc_variance(weights, cov): 
    """Function that calculates portfolio variance using assigned weights for each
    asset and variance matrix.
    
    Expected portfolio variance =  (Weights.T * CovMatrix* Weights)
    
    Parameters:
        weights (numpy array): Weights allocated to assets in portfolio.
            
        cov (numpy matrix): Correlation matrix of assets in portfolio.
    
    Returns: 
        Float: Portfolio variance
    """
    var = np.dot(weights.flatten(), np.matmul(cov, weights).flatten())
    return var

class Portfolio: 
    def __init__(self, filename, exchange, toggle):
        self.toggle_ = toggle
        #Creates self.portfolio_ and self.portfolioAssetType_
        self.readFile(filename)
        self.updatePortfolioParams(exchange)        
            
    def updatePortfolioParams(self, exchange): 
        """Function that calls other functions in calculating the covariance
        matrix for both month and year using volatility, as well as the
        arithmetic returns for both month and year via the exchange object.
        This function is instantiated when portfolio object instance is declared.
        
        Parameters:
            exchange (Class instance): A defined Class instance of exchange.
        """
        self.checkPortfolio(exchange)
        self.getAllAssetDict(exchange)            
        self.buildCovMat(exchange)
        self.buildCovMatMonth(exchange)
        self.buildARMonth(exchange)
        self.buildAR(exchange)
    
        
    def readFile(self, filename): 
        """Function that reads in a given excel spreadsheet's 'Portfolio'
        and 'Portfolio_Asset' sheets and stores the content as a dataframe in 
        instance variable.
        
        Parameters:
            filename (string): Path to csv/excel file. 
        
        """
        self.portfolio_ = pd.read_excel(filename, sheetname="Portfolio", 
                                        header=0, index_col=0)
        
        #Added new code
        self.portfolioAssetType_ = pd.read_excel(filename, sheetname="Portfolio_AssetType", 
                                        header=0, index_col=0)
        
        #Add column names
        #self.portfolioAssetType_.columns = ["Weights", "Min", "Max"]
        
    def getStockNameIndex(self, exchange):
        """Function that retrieves the stocks name and the corresponding
        entry index.
               
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
        
        Returns:
            dict: Key: stock name, value: index
            
        Raises:
            Exception: Either when no asset is declared in portfolio or one of
            the asset in portfolio is not found in the exchange class.
            
        """
        
        #Check for empty entries in portfolio
        if(self.portfolio_.shape[0] == 0): 
            raise Exception("Portfolio: Empty portfolio, please enter a valid \
                            portfolio")
        
        #Get set of stocks as instantiated in exchange class
        stocks = set(exchange.getStocks())
        
        #Define a dictionary to capture stock name and corresponding index
        stock_entry = {}
        
        
        #Compares the asset entry and check if it is defined in exchange 
        for i in range(self.portfolio_.shape[0]): 
            stock = self.portfolio_.index[i]
            if(stock not in stocks): 
                string = "Portfolio: " + str(stock) + " not found in stock \
                exchange"
                raise Exception(string)
            stock_entry[stock] = i
            
        #print(stock_entry)
        return stock_entry
    
    
    def checkPortfolioAssetClassName(self, exchange):
        """Function that conducts a simple sanity check on the validity of input 
        portfolio asset class names. Function called under checkPortfolio function.
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
            
        Raises:
            Exception: Either no asset class name is declared in portfolio or 
            one of the asset class name in portfolio is not found in the 
            exchange class referencing (asset.csv).
        """
        
        #Get the set of stocks as instantiated in exchange class
        stocks = set(exchange.getStocks())
            
        #print(self.portfolio_)
        #Compares the asset entry and check if it is defined in exchange 
        for i in range(self.portfolio_.shape[0]): 
            stock = self.portfolio_.index[i]
            if(stock not in stocks): 
                string = "Portfolio: " + str(stock) + " not found in stock exchange"
                raise Exception(string)
        
        #Check for empty entries
        if(self.portfolio_.shape[0] == 0): 
            raise Exception("Portfolio: Empty portfolio, please enter a valid portfolio")
        
        return None
        
    def checkPortfolioAssetType(self, exchange):
        """Function that conducts a sanity check on portfolio asset type inputs
        . Executed under checkPortfolio function.
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
            
        Raises:
            Exception: Either when no asset type is declared in portfolio or 
            one of the asset type in portfolio is not found in the exchange 
            class.
        """
        
        #Get our source of truth on asset types from exchange object.
        asset_types = exchange.asset_types_ 
        
        #Create a dictionary to store information on assigned weights for
        #each asset type
        asset_type_weight_dict = {}
        
        #Compares the asset types entry and check if it is defined in exchange
        N = self.getNAssetTypes()
        
        for i in range(N):
            #Reading PortfolioAssetType
            asset_type = self.portfolioAssetType_.index[i]
            if(asset_type not in asset_types): 
                string = "Asset type: " + str(asset_type) + " not found in stock\
                exchange"
                raise Exception(string)
            
        #Check for empty entries
        if(N == 0): 
            raise Exception("Portfolio: No asset type inputs found")
        
        assetTypeWeights = np.zeros((N,1))
        
        #Get the list of asset types
        self.assetTypeName_ = asset_type_weight_dict.keys()
        
        #Initial weights in 2nd column of portfolio_asset sheet
        for i in range(N):
            assetTypeWeights[i] = self.portfolioAssetType_.iloc[i,0]
        
        #Regularize the asset type weights to 1.
        assetTypeWeights = assetTypeWeights/np.sum(assetTypeWeights)
        
        #self.assetTypeWeights_ = assetTypeWeights
        
        # check for min(3rd column of portfolio_asset sheet) and 
        # max(4th column of portfolio_asset sheet) weights
        minAssetTypeWeights = np.zeros((N,1))
        maxAssetTypeWeights = np.zeros((N,1))
        
        for i in range(N):
            minAssetTypeWeights[i] = self.portfolioAssetType_.iloc[i,1]
            if minAssetTypeWeights[i] < 0:
                raise Exception("Min asset type weights should be at least 0")
            if minAssetTypeWeights[i] > assetTypeWeights[i]:
                raise Exception("Min asset type weights should be smaller than initialised weights")
        
            maxAssetTypeWeights[i] = self.portfolioAssetType_.iloc[i,2]
            
            if maxAssetTypeWeights[i] < 0:
                raise Exception("Weights should be at least 0")
            if maxAssetTypeWeights[i] < minAssetTypeWeights[i]:
                raise Exception("Max weights should all be more than Min weights")
            if maxAssetTypeWeights[i] < assetTypeWeights[i]:
                raise Exception("Max weights should be larger than initialised weights")
        #self.maxAssetTypeWeights_ = maxAssetTypeWeights    
        
        if(np.sum(maxAssetTypeWeights)<1):
            raise Exception("Maximum weights add up to less than 1")
        
        #Store all min,max and initial weights into dictionary.
        for i in range(N):
            asset_type_name = self.portfolioAssetType_.index[i]
            #Store the information into dictionary with extracted scalars values
            
            asset_type_weight_dict[asset_type_name] = {
                                        'Weights': assetTypeWeights[i].item(),\
                                        'Min' : minAssetTypeWeights[i].item(),\
                                        'Max' : maxAssetTypeWeights[i].item()
                                      }
        
        #Store result as instance variable
        self.asset_type_weight_dict_ = asset_type_weight_dict
        
        return None
    
    # Check that assets input in portfolio are found on stock exchange
    def checkPortfolio(self, exchange): 
        """Function that reads in a given exchange class instance
        and do a sanity check for asset validity and weight assignment.
        Stores the weights of the portfolio into class instance variable.
        
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
            
            (Newly added)
            constraint_toggle (int): An integer value passed in under simulator.py 
            that affects the type of checks. The parameters should be either of the following:
                1. Sanity check for asset classes input only. 
                2. Sanity check for asset types input only. 
                3. Sanity check for both asset classes and asset types inputs. 
            
        Raises:
            Exception: Either when no asset is declared in portfolio or one of
            the asset in portfolio is not found in the exchange class or if 
            toggle value is invalid.
        """
        
        # Case 1
        if int(self.toggle_) == 1:
            """Sanity check on input stocks. Same as original code previously where
            #optimization is done using just asset classes. Processes columns
            A,B,C,D in 'Portfolio' sheet.
            """
            self.checkPortfolioAssetClassName(exchange)
                
            N = self.getNAssets()
            weights = np.zeros((N,1))
            
            #Initial weights in 0th column(assets by default becomes the index 
            #of dataframe)
            for i in range(N):
                weights[i] = self.portfolio_.iloc[i,0]
                
            #Regularize the weights to 1
            weights = weights/np.sum(weights)
            self.weights_ = weights 
    
            #check for min and max weights
            minWeights = np.zeros((N,1))
            maxWeights = np.zeros((N,1))
            
            for i in range(N):
                minWeights[i] = self.portfolio_.iloc[i,1]
                if minWeights[i] < 0:
                    raise Exception("Min weights should be at least 0")
                if minWeights[i] > weights[i]:
                    raise Exception("Min weights should be smaller than initialised weights")
            
                maxWeights[i] = self.portfolio_.iloc[i,2]
                if maxWeights[i] < 0:
                    raise Exception("Weights should be at least 0")
                if maxWeights[i] < minWeights[i]:
                    raise Exception("Max weights should all be more than Min weights")
                if maxWeights[i] < weights[i]:
                    raise Exception("Max weights should be larger than initialised weights")
            
            self.minWeights_ = minWeights
            self.maxWeights_ = maxWeights    
            
            #added checks for minweights to not exceed 1
            if(np.sum(minWeights)>1):
                raise Exception("Minimum weights add up exceeds 1")
            
            if(np.sum(maxWeights)<1):
                raise Exception("Maximum weights add up to less than 1")
                
        # Case 2
        elif int(self.toggle_) == 2:
            """
            Conducts a sanity check for asset type weights input and splits each
            asset type weights evenly into all constituents asset classes.
            Max weights for each asset classes under each asset type will be 
            set to the max weights set for the asset type.
            
            Similar for min weights for each asset classes, it would be set to 0.
            This is to facilitate optimization process where to allow some asset
            class to have be assigned either 0 or max weights in the event of
            extreme case of optimization where only 1 asset has full entire weights
            and the rest being 0.
            
            No checks is done on the "Portfolio" Sheet.
            """
            
            #Generates self.asset_type_weight_dict
            self.checkPortfolioAssetType(exchange)
            
            #Create weights, minweights, maxweights vectors corresponding to
            #all asset classes relevant to all asset type considered.
            
            # Idea is to create the same table as seen in the "Portfolio" sheet's
            # first four columns as in case 1
            appended_data = []
            for assetTypeName in self.assetTypeName_:
                temp_df = exchange.asset_df_[exchange.asset_df_['Type'] == assetTypeName].copy()
                
                #Get number of asset classes
                no_asset_classes = len(temp_df)
                print(f"Number of asset classes in {assetTypeName} : {len(temp_df)}")
                
                #print(self.asset_type_weight_dict_)
                # Divide the initial weights of asset type evenly to asset classes
                # of the same asset type
                temp_df["Weights"] = self.asset_type_weight_dict_[assetTypeName]["Weights"]/no_asset_classes
                temp_df["Min"] = 0
                temp_df["Max"] = self.asset_type_weight_dict_[assetTypeName]["Max"]
                
                #print(temp_df.head())

                #Append temporary dataframe into list
                appended_data.append(temp_df)
            
            
            appended_data_df = pd.concat(appended_data)
            
            #Drop unnecessary columns
            appended_data_df.drop(['Type', 'AR', 'Volatility'], axis = 1, inplace = True)
            appended_data_df.set_index('Name',inplace = True)
            #Adjust the dataframe to look the same as the first 4 column by
            #setting the index of the dataframe to be asset class name column
            self.portfolio_ = appended_data_df.copy()
            
            del appended_data_df
            
            #Convert series to column-wise numpy array
            weights = self.portfolio_["Weights"].values
            
            #Reshape to column vector
            weights= weights.reshape(-1,1)
            #print(f"Weights: {weights}")
            
            #Regularize the weights to 1
            weights = weights/np.sum(weights)
            self.weights_ = weights 
    
            N = len(weights)
            #check for min and max weights
            
            #Convert series to column-wise numpy array
            minWeights = self.portfolio_["Min"].values
            for i in range(N):
                if minWeights[i] > weights[i]:
                    raise Exception("One of the initial weights for asset\
                                    is negative")
            
            #Reshape to column vector
            minWeights = minWeights.reshape(-1,1)
            self.minWeights_ = minWeights
            
            #Convert series to column-wise numpy array
            maxWeights = self.portfolio_["Max"].values
            for i in range(N):
                if maxWeights[i] < 0:
                    raise Exception("Weights should be at least 0")
                if maxWeights[i] < minWeights[i]:
                    raise Exception("Max weights should all be more than Min weights")
                if maxWeights[i] < weights[i]:
                    raise Exception("Max weights should be larger than initialised weights")             
            
            #Reshape to column vector
            maxWeights = maxWeights.reshape(-1,1)
            
            #added checks for minweights to not exceed 1
            if(np.sum(minWeights)>1):
                raise Exception("Minimum weights add up exceeds 1")
            if(np.sum(maxWeights)<1):
                raise Exception("Maximum weights add up to less than 1")
            
            self.maxWeights_ = maxWeights  
            
        #Case 3
        else: 
            #Sanity check on asset type weights as in case 2
            self.checkPortfolioAssetType(exchange)
            
            #Sanity check on asset class name inputs as in case 1
            self.checkPortfolioAssetClassName(exchange)
            
            # Process the names of asset classes and retrieve their
            # asset types and update into new column
            
            for i in range(self.portfolio_.shape[0]):
                asset_class = self.portfolio_.index[i]
                asset_type = exchange.getAssetTypeForAssetClass(asset_class)
                
                if not asset_type:
                    raise Exception(f"No valid asset type found for {asset_class}")
                    #fill in the asset type information into the last column
                else:
                    self.portfolio_.loc[self.portfolio_.index[i],'asset_type'] = asset_type
            
            
            # Get a set of asset type names entered in 'Portfolio AssetType' sheet
            portfolioAssetType = set(self.portfolioAssetType_.index.unique())
            
            if portfolioAssetType != set(self.portfolio_['asset_type'].unique()):
                raise Exception("The input asset classes did not represent \
                                all input asset types in the porfolio \
                                excel file")
            
            # Go through each asset type and check the input weights. Filter
            
            #print(self.portfolioAssetType_)
            #print(self.portfolio_)
            for asset_type in portfolioAssetType:
                
                #Extract the assigned asset type weights
                asset_type_weight = self.portfolioAssetType_.loc[asset_type, 'Weight']
                asset_type_min_weight = self.portfolioAssetType_.loc[asset_type, 'Weight_min']
                asset_type_max_weight = self.portfolioAssetType_.loc[asset_type, 'Weight_max']
                
                asset_type_df = self.portfolio_[self.portfolio_['asset_type'] == asset_type]
                
                #print(asset_type)
                #print(asset_type_df)
                
                # Check the sum of specified weights for each asset class under
                # sepcific asset type equals to the specified weights for the asset
                # type.
                
                weight_assettype_sum = asset_type_df['Weight_assettype'].sum()
                #print(weight_assettype_sum)
                if not math.isclose(weight_assettype_sum, asset_type_weight, rel_tol=1e-09):
                    raise Exception(f"Sum of initial weights for {asset_type}'s asset type \
                                    is not equal to asset type initial weight \
                                    ")
                    
                    
                min_weight_assettype_sum = asset_type_df['Min_assettype'].sum()
                #print(min_weight_assettype_sum)
                if not math.isclose(min_weight_assettype_sum, asset_type_min_weight, rel_tol=1e-09):
                    raise Exception(f"Sum of specified min weights for {asset_type}'s asset \
                                    classes is not equal to asset type initial \
                                    weight")
                    
                max_weight_assettype_sum = asset_type_df['Max_assettype'].sum()
                #print(max_weight_assettype_sum)
                if not math.isclose(max_weight_assettype_sum, asset_type_max_weight, rel_tol=1e-09):
                    raise Exception(f"Sum of specified max weights for {asset_type}'s asset \
                                    classes is not equal to asset type initial \
                                    weight")
                
            # Get the weights of the asset classes which represents the further
            # break down of asset type weights. The weights should be between 0
            # and 1.
            N = self.getNAssets()
            weights = np.zeros((N,1))
            for i in range(N):
                weights[i] = self.portfolio_.iloc[i,3] #column E
            
            #Regularize
            weights = weights/np.sum(weights)
            self.weights_ = weights 
            
            
            #check for min and max weights
            minWeights = np.zeros((N,1))
            maxWeights = np.zeros((N,1))
            
            for i in range(N):
                minWeights[i] = self.portfolio_.iloc[i,4] #Column F
                if minWeights[i] < 0:
                    raise Exception("Min weights should be at least 0")
                if minWeights[i] > weights[i]:
                    raise Exception("Min weights should be smaller than initialised weights")
                    
                maxWeights[i] = self.portfolio_.iloc[i,5]
                
                if maxWeights[i] < 0:
                    raise Exception("Weights should be at least 0")
                if maxWeights[i] < minWeights[i]:
                    raise Exception("Max weights should all be more than Min weights")
                if maxWeights[i] < weights[i]:
                    raise Exception("Max weights should be larger than initialised weights")
            
            self.minWeights_ = minWeights
            self.maxWeights_ = maxWeights
            
            if(np.sum(minWeights)>1):
                raise Exception("Minimum weights add up exceeds 1")
                
            if(np.sum(maxWeights)<1):
                raise Exception("Maximum weights add up to less than 1")
            
        return None
    
    # Get number of assets within portfolio 
    def getNAssets(self):
        """ Function that checks the number of assets defined in portfolio
        sheet. Assuming no duplicates.
        
        Returns: 
            int: Number of assets in portfolio input.
        """
        return self.portfolio_.shape[0]
    
    # Get number of asset types within portfolio 
    def getNAssetTypes(self):
        """ Function that checks the number of asset types defined in portfolio
        asset type sheet. Assuming no duplicates.
        
        Returns: 
            int: Number of asset types
        """
        return self.portfolioAssetType_.shape[0]
    
    # Get number of asset types within portfolio 
    def getNAssetTypesNames(self):
        """ Function that retrieves the names of asset types.
        
        Returns: 
            DataFrame index list: List of Asset type names
        """
        return self.portfolioAssetType_.index
    
    # Build covariance matrix for specified portfolio assets
    # - note that this is for annual basis
    def buildCovMat(self, exchange): 
        """ Function that generates an annual covariance matrix of returns
        (numpy matrix) as a class instance variable for assets in portfolio 
        sheet calculated by Cov(X,Y) = Corr(X,y)*Std(X)*Std(y).   
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
        """

        N = self.portfolio_.shape[0]
        cov = np.zeros((N, N))
        # indices should correspond to position in portfolio (row major order)
        for i in range(N): 
            for j in range(N): 
                p = exchange.getCorr(self.portfolio_.index[i],
                                          self.portfolio_.index[j])
                sd_i = exchange.getSD(self.portfolio_.index[i])
                sd_j = exchange.getSD(self.portfolio_.index[j])
                cov_ij = p * sd_i * sd_j 
                cov[i, j] = cov_ij
                
                #Redundant since looping through all entries
                #if(i != j): 
                   #cov[j, i] = cov_ij
        self.cov_ = cov 
        return None
    
    
    # Build covariance matrix - note that this is for monthly basis
    def buildCovMatMonth(self, exchange): 
        """Function that generates a monthly equivalent covariance matrix
        (numpy matrix) as a class instance variable for assets defined in 
        portfolio sheet by referencing exchange class information. Separately, 
        the lower triangluar matrix from cholesky decomposition is also 
        computed into a class instance variable.
        
        Formula linking covariance and correlation
        Covariance(X,Y) = Corrrelation(X,Y)*Std(X)*Std(y)     

        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.

        """
        N = self.portfolio_.shape[0]
        cov = np.zeros((N, N))
        # indices should correspond to position in portfolio (row major order)
        for i in range(N): 
            for j in range(N): 
                
                # Get correlation, standard deviations and calculate covariance
                # value of 2 assets
                p = exchange.getCorr(self.portfolio_.index[i],
                                          self.portfolio_.index[j])
                sd_i = exchange.getSDMonth(self.portfolio_.index[i])
                sd_j = exchange.getSDMonth(self.portfolio_.index[j])
                cov_ij = p * sd_i * sd_j 
                cov[i, j] = cov_ij
                
                #Redundant since looping through all entries
                #if(i != j): 
                    #cov[j, i] = cov_ij
        self.covMonth_ = cov 
        
        #Cholesky decomposition returning lower triangular numpy matrix
        self.L_ = np.linalg.cholesky(self.covMonth_)
        return None
    
    # Build vector to get AR (annual)
    def buildAR(self, exchange): 
        """Function that generates a numpy array as a class instance variable
        storing arithmetic returns of each asset in portfolio by
        referencing exchange class.
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
        """
        
        N = self.portfolio_.shape[0]
        ar = np.zeros((N, 1))
        for i in range(N): 
            ar[i] = exchange.getAR(self.portfolio_.index[i])
        self.ar_ = ar 
        return None
    
    # Build vector to get AR (monthly)
    def buildARMonth(self, exchange): 
        """Function that generates a numpy array as a class instance variable
        storing monthly equivalent arithmetic returns of given portfolio
        assets by referencing exchange class that was instantiated before 
        Portfolio class instantiation.
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
        """
        N = self.portfolio_.shape[0]
        ar = np.zeros((N, 1))
        # indices should correspond to position in portfolio 
        for i in range(N):
            ar[i] = exchange.getARMonth(self.portfolio_.index[i])
        self.arMonth_ = ar
        return None
    
    # Get cov matrix across assets
    def getCovMat(self): 
        """Getter function for the monthly arithmetic return of an asset.
        
        Returns:
            float: Monthly arithmetic return of an asset
        """
        return self.cov_
    
    # Get cov matrix across assets (by month)
    def getCovMatMonth(self): 
        """Getter function for the monthly arithmetic return of an asset.
        
        Returns:
            float: Monthly covariance of an asset
        """
        return self.covMonth_
    
    # Get AR annual for individual assets
    def getAR(self):
        """Getter function for the annual arithmetic return of an asset.
        
        Returns:
            float: Annual arithmetic return of an asset
        """
        return self.ar_
    
    # Get AR montly for individual assets
    def getARMonth(self): 
        """Getter function for the monthly arithmetic return of an asset.
        
        Returns:
            float: Monthly arithmetic return of an asset
        """
        return self.arMonth_
    
    # Get SD monthly for portfolio 
    def getSDMonth(self): 
        """Function that calculates the portfolio volatility via taking the square
        root of portfolio's variance calculated in calc_variance function.
        
        Returns: 
            float: Monthly volatility of an asset.
        """
        return np.sqrt(calc_variance(self.weights_, self.cov_))
    
    #  Get portfolio weights
    def getWeights(self): 
        """Function that returns the weights in a reshape form.
        
        Returns: 
            (numpy array): numpy array that is reshaped
        """
        return np.reshape(self.weights_, (self.getNAssets,1))
    
       
    def updateWeights(self, weights): 
        """Function that compares class instance variable weight data types and 
        calculated weights as well as the shape prior to updating. 
        
        Parameters:
            weights (numpy array): Last known calculated/assign weights 
            assigned to assets in a portfolio.
        
        """
        
        if(type(weights) != type(self.weights_)):
            raise TypeError("Portfolio: Weights data type does not match")
        if(weights.shape != self.weights_.shape): 
            raise Exception("Portfolio: Shape of weights does not match portfolio")            
        self.weights_ = weights
        return None
        
    # MC simulation related functions    
    def getRandomARMonthIndiv(self): 
        """Function that generates a random arithmetic return variable by using
        correlated random variable(asset) using Cholesky decomposition of Covariance
        matrix and standard normals, subsequently added to the current vector 
        of arithmetic returns for assets in portfolio considered.
        
        Cholesky decomposition of a Hermitian positive-definite matrix A is a
        decomposition of the form A = [L][L]T. People use it to generate 
        correlated random variables by multiplying the lower triangular 
        from decomposing covariance matrix by standard normals. 
        
        Reference:
        https://towardsdatascience.com/the-significance-and-applications-of-covariance-matrix-d021c17bce82)
        
        Returns: 
            float: Monthly arithmetic return + correlated random variables
        
        """
        N = self.getNAssets()
        Z = np.random.normal(size=(N, 1))
        returns = self.arMonth_ + np.inner(self.L_, np.transpose(Z))
        return returns 

    def checkWeightShape(self, weights):
        """Function that checks if calculated weights vector shape matches the 
        asset involved.
        
        Returns: 
            bool: Whether the weight vector length matches the number of assets
            considered.
        """
        
        N = self.getNAssets()
        print(weights.shape)
        if(weights.shape != (N, 1)): 
            return False
        else: 
            return True
    
    def getAllAssetDict(self,exchange):
        """Function that retrieves asset_dict in Exchange.py and stores as
        one of the portfolio instance variable.
        
        Parameters:
            exchange (class instance): Python class instance storing Exchange 
            information.
        """
        self.allAssetDict_ = exchange.asset_dict_
        return None
    