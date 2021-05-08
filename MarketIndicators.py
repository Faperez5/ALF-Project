import math
import numpy as np
import pandas as pd
import talib
class MarketIndicators:

    def __init__(self,marketInformation):
        self.marketInformation = marketInformation
        
        self.RSI = self.calculateRSI(self.marketInformation.closingPrices)
        self.EMA10 = talib.EMA(self.marketInformation.closingPrices.values, 10)[-1]
        self.EMA20 = talib.EMA(self.marketInformation.closingPrices.values, 20)[-1]
        self.MACD = self.calculateMACD(self.marketInformation.closingPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(self.marketInformation.lowestPrices)
        self.MA10 = None
        self.MA3 = None
        self.stochasticRSI = None
        self.ATR = self.calculateATR(self.marketInformation.closingPrices,
                                     self.marketInformation.lowestPrices, 
                                     self.marketInformation.highestPrices)
    
    def __str__(self):
        output = "\n\tIndicators: "
        output += "\n\tEMA10 = {}".format(self.EMA10)
        output += "\n\tEMA20 = {}".format(self.EMA20)
        output += "\n\tMinimal Previous Price = {}".format(self.minimalLowestPrice)
        output += "\n\tRSI = {}".format(self.RSI)
        output += "\n\tATR = {}".format(self.ATR)
        output += "\n\tMACD = {}".format(self.MACD)
        return output

    def updateAllIndicators(self, recentPrices, lowestPrices, highestPrices):
        self.RSI = self.calculateRSI(recentPrices)
        self.EMA10 = talib.EMA(recentPrices.values, 10)[-1]
        self.EMA20 = talib.EMA(recentPrices.values, 20)[-1]
        self.MACD = self.calculateMACD(recentPrices)
        self.ATR = self.calculateATR(recentPrices, lowestPrices, highestPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(lowestPrices)


    def calculateRSI(self,recentPrices):
        periodsConsidered = 14
        differenceBetweenPrices = recentPrices.diff()[-periodsConsidered:]
        positiveDiffernece = differenceBetweenPrices.clip(lower = 0)
        negativeDifference = -1*differenceBetweenPrices.clip(upper = 0)
        upMovingAverage = positiveDiffernece.ewm(com = periodsConsidered, adjust = False).mean()
        downMovingAverage = negativeDifference.ewm(com = periodsConsidered, adjust = False).mean()
        rs = upMovingAverage / downMovingAverage
        rsi = 100 - 100 / (1 + rs)
        return rsi[-1:].values[0]

    def calculateEMA(self, recentPrices, periodsConsidered):
        return recentPrices.ewm(com = periodsConsidered, adjust = False).mean()[-1:].values[0]

    def calculateMACD(self, recentPrices):
        ewm_12= self.calculateEMA(recentPrices,12)
        ewm_24= self.calculateEMA(recentPrices,24)
        return ewm_12 - ewm_24

    def calculateATR(self,recentPrices,lowestPrices,highestPrices):
        periodsConsidered = 14
        maxValues = []
        for index,_ in enumerate(recentPrices):
            if index == 0:
                continue
            close = recentPrices[index-1]
            low = lowestPrices[index]
            high = highestPrices[index]
            maxValue = max(abs(high-low), abs(high-close),abs(close-low))
            maxValues.append(maxValue)
        
        trueRange = pd.DataFrame(maxValues)
        atr = trueRange.ewm(com = periodsConsidered, adjust = False).mean()[-1:].values[0][0]
        
        return atr

    def calculateRecentLowestPrice(self,lowestPrices):
        periodsConsidered = 25
        lowestPrices = lowestPrices[-periodsConsidered:]
        return min(lowestPrices)