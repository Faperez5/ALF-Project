import talib

class MarketIndicators:

    def __init__(self,marketInformation):
        self.marketInformation = marketInformation
        
        self.RSI = self.calculateRSI(self.marketInformation.closingPrices)
        self.EMA10 = self.calculateEMA(self.marketInformation.closingPrices, 10)
        self.EMA20 = self.calculateEMA(self.marketInformation.closingPrices, 20)
        self.EMA200 = self.calculateEMA(self.marketInformation.closingPrices,200)
        self.MACD = self.calculateMACD(self.marketInformation.closingPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(self.marketInformation.lowestPrices)
        self.maximalHighestPrice =self.calculateRecentHighestPrice(self.marketInformation.highestPrices)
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
        output += "\n\tEMA200 = {}".format(self.EMA200)
        output += "\n\tMinimal Previous Price = {}".format(self.minimalLowestPrice)
        output += "\n\tRSI = {}".format(self.RSI)
        output += "\n\tATR = {}".format(self.ATR)
        output += "\n\tMACD = {}".format(self.MACD)
        return output

    def updateAllIndicators(self, recentPrices, lowestPrices, highestPrices):
        self.RSI = self.calculateRSI(recentPrices)
        self.EMA10 = self.calculateEMA(recentPrices, 10)
        self.EMA20 = self.calculateEMA(recentPrices, 20)
        self.EMA200 = self.calculateEMA(recentPrices,200)
        self.MACD = self.calculateMACD(recentPrices)
        self.ATR = self.calculateATR(recentPrices, lowestPrices, highestPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(lowestPrices)
        self.maximalHighestPrice = self.calculateRecentHighestPrice(highestPrices)


    def calculateRSI(self,recentPrices):
        periodsConsidered = 14
        rsi = talib.RSI(recentPrices,periodsConsidered)[-1]
        return rsi

    def calculateEMA(self, recentPrices, periodsConsidered):
        return talib.EMA(recentPrices.values, periodsConsidered)[-1]

    def calculateMACD(self, recentPrices):
        ewm_12= self.calculateEMA(recentPrices,12)
        ewm_24= self.calculateEMA(recentPrices,24)
        return ewm_12 - ewm_24

    def calculateATR(self,closeProces,lowestPrices,highestPrices):
        periodsConsidered = 14
        atr = talib.ATR(highestPrices, lowestPrices, closeProces, periodsConsidered)[-1]
        return atr

    def calculateRecentLowestPrice(self,lowestPrices):
        periodsConsidered = 14
        lowestPrices = lowestPrices[-periodsConsidered:]
        return min(lowestPrices)
    
    def calculateRecentHighestPrice(self,highestPrices):
        periodsConsidered = 14
        highestPrices = highestPrices[-periodsConsidered:]
        return max(highestPrices)