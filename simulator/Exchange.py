# -*- coding: utf-8 -*-
"""
Created on Wed Jun 23 17:02:22 2021

@author: LTA_LEONGH
@brief: this class holds the information that is contained on a "stock exchange", 
which lists the possible assets available for the simulation, and their individual 
asset information 
"""

import pandas as pd 
import numpy as np
from Asset import Asset

class Exchange: 
    """Class storing information contained in an "exchange", listing 
    possible information such as asset type, arithmetic return and volatility 
    as given in the excel sheet 'Asset.csv'. This class is imported under 
    Exchange.py file.
    """
    
    
    # parse metadata from csv about the various asset classes 
    def __init__(self, filename):
        self.asset_dict_, self.asset_types_, self.asset_df_ = self.parseAssets(filename)
        self.corr_ = self.parseCorrelation(filename)
        
    
    #Newly added
    def getAssetTypeForAssetClass(self, assetClassName):
        """This function reads in the content an excel file's 'Assets' sheet 
        and generates a set of unique asset types based on the information in 
        the sheet.
        
        Parameters:
            assetClassName (string): Name of asset class of interest.
        
        Returns: 
            String: Name of asset type for a specific asset class of interest.
        """
        return self.asset_dict_[assetClassName].getAssetType()
    
        
    
    def parseAssets(self, filename): 
        """This function reads in the content an excel file's Assets sheet and
        creates an asset object for each asset in the content which is then 
        stored in a python dictionary.
        
        Parameters:
            filename (string): Path to csv/excel file.
        
        Returns: 
            asset_dict (Python dict): Dictionary with asset name as key; object storing 
            asset information as value.
            
            asset_type (Python set): Set of asset types listed in 'asset.csv'.
            
            assets (Dataframe): Dataframe containing assets' types, AR and 
            volatility information.
        """
        
        # Read the csv file
        assets = pd.read_excel(filename, sheetname="Assets", header=0)
        asset_dict = {}
        
        # Check if the content has exactly 4 columns relating to
        # Asset Class	Asset Type	Arithmetic Return	Volatility

        if(len(assets.columns)!= 4): 
            raise Exception("Stock Exchange: Each asset should have 3 properties")
            
        assets.columns=['Name', 'Type', 'AR', 'Volatility']
        
        # Drop rows which have invalid data
        assets.dropna(inplace=True)
        
        # Added variable to store all asset type 
        assets_type = set()
        
        # Create an Asset object storing asset class information such as name,type
        # AR and volatility.
        for i in range(len(assets)): 
            newAsset = Asset(assets.iloc[i]['Name'], 
                             assets.iloc[i]['Type'], 
                             float(assets.iloc[i]['AR'])/100.0, 
                             float(assets.iloc[i]['Volatility']/100.0))
            
            #Add the asset type name into set variable if it is not included.
            assets_type.add(assets.iloc[i]['Type'])
            asset_dict[assets.iloc[i]['Name']] = newAsset
            
        return asset_dict, assets_type, assets
    
    def parseCorrelation(self, filename): 
        """ This function reads in the content an excel file's 'Correlation'
        sheet and creates a multi-level dataframe storing correlation values
        between asset classes in a memory efficient way.
        
        Parameters:
            filename (string): Path to csv/excel file. 
        
        Returns: 
            dataframe: A multi-index dataframe of asset combinations as index 
            with values being correlation coefficients.
        """
        corr = pd.read_excel(filename, sheetname="Correlation", header=0)
        
        # Check that correlation matrix should be a square matrix
        if(corr.shape[0] != corr.shape[1]): 
            raise Exception("Stock Exchange: Correlation matrix should be a square matrix")
            
        # Check that correlation matrix should have as many entries as number of stocks
        if(corr.shape[0] != len(self.asset_dict_)):
            raise Exception("Stock Exchange: Correlation matrix should have as many items as stock exchange")
        
        # Check that all items in correlation matrix are on stockExchange and vice versa. 
        # Number of entries must match the assets considered
        if(len(set(self.asset_dict_.keys()).intersection(set(corr.index))) != corr.shape[0]):
            raise Exception("Stock Exchange: Items in correlation matrix and stockExchange are not identical")
        
        #Unstack the index which moves the column names into higher level index
        edges = pd.DataFrame(corr.unstack(level=0))        
        edges.dropna(inplace=True)
        
        #Reset index and original index has been set as one of the columns
        edges.reset_index(inplace=True, drop=False)
        
        #Set column names
        edges.columns=["Asset 1", "Asset 2", "Corr Coeff"]
        edges.set_index(["Asset 1", "Asset 2"], inplace=True)
        
        # Check that the number of valid entries correlates to the number of "edges"
        if(edges.shape[0] != (0.5 * corr.shape[0] * (corr.shape[0] -1) + corr.shape[0])):
            raise Exception("Stock Exchange: Missing values in the correlation matrix")
        
        return edges
    
    # Get set of stocks currently listed on stock exchange via set function
    def getStocks(self): 
        """Extract and returns the set of asset_dict keys which stores the 
        stocks info.
        
        Returns: 
            set: Set of stocks name.
        """
        stocks = set(self.asset_dict_.keys())
        return stocks
        
    # Check if stock is currently listed on stock exchange 
    def isStockonExchange(self, assetName): 
        """Function that check membership of a given asset name with defined 
        asset dictionary: asset_dict
        
        Parameters:
            assetName (string): Name of an asset of interest.
        
        Returns: 
            bool: Status of whether an asset class name is in the "Exchange".
        """
        if(assetName not in set(self.asset_dict_.keys())):
            return False
        else: 
            return True
    
    # Similar to isStockonExchange, but for asset type in particular.
    def isAssetTypeonExchange(self, assetType): 
        """Function that check membership of a given asset type with defined 
        asset type dictionary: asset_type_dict
        
        Parameters:
            assetType(string): Name of an asset type of interest.
        
        Returns: 
            bool: Status of whether an asset type is in the "Exchange".
        """
        if(assetType not in set(self.asset_type_dict_.keys())):
            return False
        else: 
            return True
    
    # Get correlation factor between 2 asset classes
    def getCorr(self, asset1, asset2):         
        """Extract the correlation value in corr_, a multi level index dataframe
        
        Parameters:
            asset1 (string): Name of first asset of interest.
                
            asset2 (string): Name of second asset of interest.
        
        Returns: 
            float: Correlation value between given assets if both assets 
            exist in the correlation matrix.
        
        Raises: 
            ValueError: If either asset1 or asset2 are not found in correlation
            matrix.
        """
        if((asset1, asset2) in self.corr_.index): 
            return self.corr_.loc[(asset1, asset2)]
        elif((asset2, asset1) in self.corr_.index): 
            return self.corr_.loc[(asset2, asset1)]
        else: 
            string = "Stock Exchange: No correlation value found between " + str(asset1) + " and " + str(asset2)
            raise ValueError(string)

    # Get S.D. of particular asset class
    def getSD(self, assetName): 
        """Extract the standard deviation/volatility value in asset dictionary:
        asset_dict, 

        Parameters:
            assetName (string): Name of an asset of interest.
            
        Returns: 
            float: Annual standard deviation/volatility of an asset.
        
        Raises: 
            ValueError: If given asset name does not exist in asset dictionary.
        """
        if(not self.isStockonExchange(assetName)): 
            string = "Stock Exchange: No such asset called " + str(assetName)
            raise ValueError(string)
        else: 
            asset = self.asset_dict_[assetName]
            return asset.getVolatility()
    
    def getAssetTypeSD(self, assetType): 
        """Extract the standard deviation/volatility value in asset type 
        dictionary: asset_type_dict, 

        Parameters:
            assetType (string): Name of an asset type of interest.
            
        Returns: 
            float: Annual standard deviation/volatility of an asset type.
        
        Raises: 
            ValueError: If given asset name does not exist in asset dictionary.
        """
        if(not self.isAssetTypeonExchange(assetType)): 
            string = "Stock Exchange: No such asset called " + str(assetType)
            raise ValueError(string)
        else: 
            asset_type = self.asset_type_dict_[assetType]
            return asset_type.getVolatility()
    
    
    # get S.D. monthly of particular asset class
    def getSDMonth(self, assetName): 
        """ Extract the monthly volatility/standard deviation value of an asset
        in asset_dict if exists.
        
        Parameters:
            assetName (string): Name of an asset of interest.
        
        Returns: 
            float: Calculated monthly volatility/standard deviation of an asset.
        
        Raises: 
            ValueError: If given asset name does not exist in asset dictionary.
        """
        if(not self.isStockonExchange(assetName)): 
            string = "Stock Exchange: No such asset called " + str(assetName)
            raise ValueError(string)
        else: 
            asset = self.asset_dict_[assetName]
            return asset.getVolatilityMonth()
    
    def getAssetTypeSDMonth(self, assetType): 
        """ Extract the monthly volatility/standard deviation value of an asset
        type in asset_type_dict if exists.
        
        Parameters:
            assetType (string): Name of an asset type of interest.
        
        Returns: 
            float: Calculated monthly volatility/standard deviation of an asset
            type.
            
        Raises: 
            ValueError: If given asset type does not exist in asset type 
            dictionary.
        """
        if(not self.isAssetTypeonExchange(assetType)): 
            string = "Stock Exchange: No such asset called " + str(assetType)
            raise ValueError(string)
        else: 
            asset_type = self.asset_type_dict_[assetType]
            return asset_type.getVolatilityMonth()
    
    
    # Get A.R of particular asset 
    def getAR(self, assetName): 
        """Extract the annual arithmetic return of an asset in asset_dict, if 
        exists.
        
        Parameters:
            assetName (string): Name of an asset of interest.
        
        Returns: 
            float: Calculated monthly arithmetic return of an asset.
        
        Raises: 
            ValueError: If given asset name does not exist in asset dictionary.
        """
        if(not self.isStockonExchange(assetName)): 
            string = "Stock Exchange: No such asset called " + str(assetName)
            raise ValueError(string)
        else: 
            asset = self.asset_dict_[assetName]
            return asset.getAR()
    
    def getAssetTypeAR(self, assetType): 
        """Extract the annual arithmetic return of an asset type in 
        asset_type_dict, if exists.
        
        Parameters:
            assetType (string): Name of an asset type of interest.
        
        Returns: 
            float: Calculated monthly arithmetic return of an asset type.
        
        Raises: 
            ValueError: If given asset type does not exist in asset dictionary.
        """
        if(not self.isAssetTypeonExchange(assetType)): 
            string = "Stock Exchange: No such asset called " + str(assetType)
            raise ValueError(string)
        else: 
            asset_type = self.asset_type_dict_[assetType]
            return asset_type.getAR()
        
    # Get A.R. monthly of particular asset 
    def getARMonth(self, assetName): 
        """Extract the monthly arithmetic return of an asset in asset_dict, if
        exists.
        
        Parameters:
            assetName (string): Name of an asset of interest.
        
        Returns: 
            float: Calculated monthly arithmetic return of
            an asset.
        
        Raises: 
            ValueError: If given asset name does not exist in asset dictionary.
        """
        if(not self.isStockonExchange(assetName)): 
            string = "Stock Exchange: No such asset called " + str(assetName)
            raise ValueError(string)
        else: 
            asset = self.asset_dict_[assetName]
            return asset.getARMonth()
    
    def getAssetTypeARMonth(self, assetType): 
        """Extract the monthly arithmetic return of an asset type in 
        asset_type_dict, if exists.
        
        Parameters:
            assetType (string): Name of an asset type of interest.
        
        Returns: 
            float: Calculated monthly arithmetic return of
            an asset.
        
        Raises: 
            ValueError: If given asset type does not exist in asset type 
            dictionary.
        """
        if(not self.isAssetTypeonExchange(assetType)): 
            string = "Stock Exchange: No such asset called " + str(assetType)
            raise ValueError(string)
        else: 
            asset_type = self.asset_type_dict_[assetType]
            return asset_type.getARMonth()