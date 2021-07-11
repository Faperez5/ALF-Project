import ta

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
        rsi = ta.momentum.RSIIndicator(recentPrices,periodsConsidered).rsi()
        return rsi[-1]

    def calculateEMA(self, recentPrices, periodsConsidered):
        ema = ta.trend.EMAIndicator(recentPrices, periodsConsidered).ema_indicator()
        return ema[-1]

    def calculateMACD_Signal(self, recentPrices):
        macdTrend = ta.trend.MACD(recentPrices, window_fast =12, window_slow =26, window_sign =9)
        macd = macdTrend.macd()
        macdsignal = macdTrend.macd_signal()
        return macd[-1] , macdsignal[-1]

    def calculateATR(self,closeProces,lowestPrices,highestPrices):
        periodsConsidered = 14
        atr = ta.volatility.AverageTrueRange(highestPrices, lowestPrices, closeProces, periodsConsidered).average_true_range()
        return atr[-1]
    
    def calculateStochastic(self,closeProces,lowestPrices,highestPrices):
        return self.calculate_k_Stochastics( 1 , closeProces ,lowestPrices, highestPrices)

    def calculate_k_Stochastics(self, k , closeProces,lowestPrices,highestPrices):
        stoch = ta.momentum.stoch_signal(highestPrices, lowestPrices, closeProces,
                                window=14,  smooth_window=3)
        return stoch[-k:]

    def calculateRecentLowestPrice(self,lowestPrices):
        periodsConsidered = 14
        lowestPrices = lowestPrices[-periodsConsidered:]
        return min(lowestPrices)
    
    def calculateRecentHighestPrice(self,highestPrices):
        periodsConsidered = 14
        highestPrices = highestPrices[-periodsConsidered:]
        return max(highestPrices)