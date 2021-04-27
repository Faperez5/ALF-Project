import math
import numpy as np

class MarketIndicators:

    def __init__(self,marketInformation):
        self.marketInformation = marketInformation
        self.RSIPeriodsConsidered = 14
        self.RSI = self.calculateRSI(self.marketInformation.closingPrices)
        self.EMA10 = self.calculateEMA(self.marketInformation.closingPrices, 10)
        self.EMA20 = self.calculateEMA(self.marketInformation.closingPrices, 20)
        self.MACD = self.calculateMACD(self.marketInformation.closingPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(self.marketInformation.lowerPrices)
        self.MA10 = None
        self.MA3 = None
        self.stochasticRSI = None
        self.ATR = None
    
    def __str__(self):
        output = "\n\tIndicators: "
        output += "\n\tEMA10 = {}".format(self.EMA10)
        output += "\n\tEMA20 = {}".format(self.EMA20)
        output += "\n\tMinimal Previous Price = {}".format(self.minimalLowestPrice)
        output += "\n\tRSI = {}".format(self.RSI)
        output += "\n\tATR = {}".format(self.ATR)
        output += "\n\tMACD = {}".format(self.MACD)
        return output

    def updateAllIndicatores(self,recentPrices, lowestPrices):
        self.RSI = self.calculateRSI(recentPrices)
        self.EMA10 = self.calculateEMA(recentPrices, 10)
        self.EMA20 = self.calculateEMA(recentPrices, 20)
        self.MACD = self.calculateMACD(recentPrices)
        self.ATR = self.calculateATR(recentPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(lowestPrices)


    def calculateRSI(self,recentPrices):
        differenceBetweenPrices = recentPrices.diff()[-self.RSIPeriodsConsidered:]
        positiveDiffernece = differenceBetweenPrices.clip(lower = 0)
        negativeDifference = -1*differenceBetweenPrices.clip(upper = 0)
        upMovingAverage = positiveDiffernece.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        downMovingAverage = negativeDifference.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        rs = upMovingAverage / downMovingAverage
        rsi = 100 - 100 / (1 + rs)
        return rsi[-1:].values[0]
        
    def calculateEMA(self, recentPrices, periodsConsidered):
        return recentPrices.ewm(com = periodsConsidered, adjust = False).mean()[-1:].values[0]

    def calculateMACD(self, recentPrices):
        ewm_12= self.calculateEMA(recentPrices,12)
        ewm_24= self.calculateEMA(recentPrices,24)
        return ewm_12 - ewm_24

    def calculateATR(self,recentPrices):
        rangeOfCalculation = 14
        rango = recentPrices[:-rangeOfCalculation]
        atr = np.std(rango)
        return atr

    def calculateRecentLowestPrice(self,lowestPrices):
        periodsConsidered = 25
        lowestPrices = lowestPrices[:-periodsConsidered]
        return min(lowestPrices)