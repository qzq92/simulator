# -*- coding: utf-8 -*-
"""
Created on Wed Jun 23 16:57:34 2021

@author: LTA_LEONGH
@brief: this class holds the information related to each asset required for 
simulation 
"""
import numpy as np 
import math 

class Asset: 
    """Class storing each asset information such as asset type, arithmetic 
    return and volatility as given in excel sheet Asset.csv. This class is
    imported under Exchange.py and Portfolio.py file.
    """
    
    # Class variables declared
    def __init__(self, name, asset_type, ar, volatility): 
        self.name_ = name 
        self.asset_type_ = asset_type 
        self.ar_ = ar
        self.volatility_ = volatility
    
    #Getter functions for class instance variable
    def getName(self):
        """Getter function for the name of an asset.
        
        Returns:
            string: Name of asset
        """
        return self.name_
    
    def getAssetType(self): 
        """Getter function for asset type of an asset.
        
        Returns:
            string: Name of asset type
        """
        return self.asset_type_
    
    def getAR(self): 
        """Getter function for arithmetic return of an asset.
        
        Returns:
            float: Arithemtic return value (annual) of asset
        """
        return self.ar_ 
    
    def getVolatility(self):
        """Getter function for annual volatility of an asset
        
        Returns:
            float: Arithemtic return value (annual) of asset
        """
        return self.volatility_
    
    
    # Convert annual arithmetic return to monthly.
    def getARMonth(self):
        """Function that converts annual arithmetic return to monthly equivalent.
        Note: AnnualReturn = (Mthreturn + 1)^12 - 1;
        Therefore Mthreturn = e^(ln (1+AnnualReturn)/12) - 1
        
        Returns:
            float: Monthly arithmetic return for asset
        """
        
        ar_month = np.exp(np.log(1.0 + self.ar_)/12.0) - 1.0
        return ar_month
    
    # Note that this returns the sd of an asset. 
    def getVolatilityMonth(self):
        """Function that calculates equivalent monthly volatility.
        Volatility in year adjusted to month is year vol/sqrt(12)

        Returns: 
            float: Monthly volatility
        """
        return self.volatility_/math.sqrt(12.0)
    
    # MC related function 
    def getRandomARMonth(self):
        """ Function that generates a random value from a normal distribution of
        mean = monthly AR &
        standard deviation = monthly volatility(non-negative)
        
        Returns: 
            float: Random variable from normal distribution defined mean and standard
        deviation
        """
        return np.random.normal(self.getARMonth(), self.getVolatilityMonth())
        
    # Print asset instance data such as name,type, arithmetic return and volatility
    def printAsset(self):
        """Function that prints asset instance variables."""
        
        print(self.name_ + " " + self.asset_type_ + " " + str(self.ar_) + " " + str(self.volatility_))
        return None

