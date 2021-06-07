import talib

class MarketIndicators:

    def __init__(self,marketInformation):
        self.marketInformation = marketInformation
        
        self.RSI = self.calculateRSI(self.marketInformation.closingPrices)
        self.EMA10 = self.calculateEMA(self.marketInformation.closingPrices, 10)
        self.EMA20 = self.calculateEMA(self.marketInformation.closingPrices, 20)
        self.EMA200 = self.calculateEMA(self.marketInformation.closingPrices,200)
        self.MACD, self.signal = self.calculateMACD_Signal(self.marketInformation.closingPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(self.marketInformation.lowestPrices)
        self.maximalHighestPrice =self.calculateRecentHighestPrice(self.marketInformation.highestPrices)
        self.stochastic = self.calculateStochastic(self.marketInformation.closingPrices,
                                                    self.marketInformation.lowestPrices, 
                                                    self.marketInformation.highestPrices)
        self.stochastic_7 = self.calculate_k_Stochastics(7, self.marketInformation.closingPrices,
                                                    self.marketInformation.lowestPrices, 
                                                    self.marketInformation.highestPrices)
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
        self.MACD, self.signal = self.calculateMACD_Signal(recentPrices)
        self.stochastic = self.calculateStochastic(recentPrices, lowestPrices, highestPrices)
        self.stochastic_7 = self.calculate_k_Stochastics(7 ,recentPrices, lowestPrices, highestPrices)
        self.ATR = self.calculateATR(recentPrices, lowestPrices, highestPrices)
        self.minimalLowestPrice = self.calculateRecentLowestPrice(lowestPrices)
        self.maximalHighestPrice = self.calculateRecentHighestPrice(highestPrices)


    def calculateRSI(self,recentPrices):
        periodsConsidered = 14
        rsi = talib.RSI(recentPrices,periodsConsidered)[-1]
        return rsi

    def calculateEMA(self, recentPrices, periodsConsidered):
        return talib.EMA(recentPrices.values, periodsConsidered)[-1]

    def calculateMACD_Signal(self, recentPrices):
        macd, macdsignal, _ = talib.MACD(recentPrices, fastperiod=12, slowperiod=26, signalperiod=9)
        return macd[-1] , macdsignal[-1]

    def calculateATR(self,closeProces,lowestPrices,highestPrices):
        periodsConsidered = 14
        atr = talib.ATR(highestPrices, lowestPrices, closeProces, periodsConsidered)[-1]
        return atr
    
    def calculateStochastic(self,closeProces,lowestPrices,highestPrices):
        stochK, stochD = talib.STOCH(highestPrices, lowestPrices, closeProces,
                                fastk_period=14, slowk_period=1, slowd_period=3)
        return stochD[-1]

    def calculate_k_Stochastics(self, k , closeProces,lowestPrices,highestPrices):
        stochK, stochD = talib.STOCH(highestPrices, lowestPrices, closeProces,
                                fastk_period=14, slowk_period=1, slowd_period=3)
        return stochD[-k:]

    def calculateRecentLowestPrice(self,lowestPrices):
        periodsConsidered = 14
        lowestPrices = lowestPrices[-periodsConsidered:]
        return min(lowestPrices)
    
    def calculateRecentHighestPrice(self,highestPrices):
        periodsConsidered = 14
        highestPrices = highestPrices[-periodsConsidered:]
        return max(highestPrices)