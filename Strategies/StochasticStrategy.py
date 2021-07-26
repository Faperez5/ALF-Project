class StochasticStrategy:

    def __init__(self):
        self.gammaBull = 0.9
        self.gammaBear = 0.5
        self.kBull = 1.4
        self.kBear = 1.4
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastMACD = None
        self.lastSignal = None
        self.lastOpenTrend = None
        self.stopLoss = None 
        self.takeProfitPrice = None
        self.currentPrice = None
        self.indicators = None
        self.codeName = "Stoch"
        self.response = {}
    
    def execute(self, indicators, price, wallet):
        self.indicators = indicators
        self.currentPrice = price
        self.resetResponse()
        if self.isFirstTrade:
            self.manageFirstTrade(wallet)
                
        elif self.isTradeOpen:
            self.manageOpenTrade(wallet)

        else:
            currentTendency = self.getMarketTendency()
            if currentTendency == "Bear":
                self.executeBear(wallet)
            elif currentTendency == "Bull":
                self.executeBull(wallet)
        self.updateLastIndicators()
        return self.response

    def resetResponse(self):
        self.response = {"trade": False , "operation": None, "dolarsToSell": 0, "cryptoToSell": 0}

    def manageFirstTrade(self, wallet):
        currentCurrency = self.getCurrencyFromWallet(wallet)
        if currentCurrency == "dolars":
            self.lastOpenTrend = "Bull"
        else:
            self.lastOpenTrend = "Bear"
        self.isTradeOpen = False
        self.updateLastIndicators()
        self.isFirstTrade = False
    
    def getCurrencyFromWallet(self,wallet):
        if wallet["dolars"] == 0 :
            return "crypto"
        return "dolars"

    def updateLastIndicators(self):
        self.lastEMA10 = self.indicators.EMA10
        self.lastEMA20 = self.indicators.EMA20
        self.lastMACD = self.indicators.MACD
        self.lastSignal = self.indicators.signal

    def manageOpenTrade(self, wallet):
        shouldCloseTrade = self.isExitCriteriaMet(self.lastOpenTrend)
        if not shouldCloseTrade:
            return
        if self.lastOpenTrend == "Bull":
            self.provideTradeInformation(wallet,  operation = "Sell")
        elif self.lastOpenTrend == "Bear":
            self.provideTradeInformation(wallet,  operation = "Buy")

        self.updateLastIndicators()
        self.isTradeOpen = False
        self.resetTradeParams()
    
    def isExitCriteriaMet(self, trend):
        stopLossIsActivated = self.priceBeatsStopLoss()
        takeProfitActivated = self.priceBeatsTakeProfitPrice()

        if trend == "Bull":
            EMA10IsUnderEMA20 = self.indicators.EMA10 < self.indicators.EMA20
            EMA10WasOverEMA20 = self.lastEMA20 < self.lastEMA10
            goodExitFound = takeProfitActivated and EMA10IsUnderEMA20 and EMA10WasOverEMA20
        elif trend == "Bear":
            EMA10IsOverEMA20 = self.indicators.EMA10 > self.indicators.EMA20
            EMA10WasUnderEMA20 = self.lastEMA20 > self.lastEMA10
            goodExitFound = takeProfitActivated and EMA10IsOverEMA20 and EMA10WasUnderEMA20

        if stopLossIsActivated or goodExitFound:
            return True
        return False

    def priceBeatsStopLoss(self):
        if self.stopLoss < self.takeProfitPrice:
            if self.currentPrice <= self.stopLoss:
                return True
        else:
            if self.currentPrice >= self.stopLoss:
                return True
        return False
    
    def priceBeatsTakeProfitPrice(self):
        if self.stopLoss < self.takeProfitPrice:
            if self.currentPrice >= self.takeProfitPrice:
                return True
        else:
            if self.currentPrice <= self.takeProfitPrice:
                return True
        return False
    
    def provideTradeInformation(self, wallet, operation):
        self.response["trade"] = True
        
        if operation == "Buy":
            self.response["operation"] = operation
            self.response["dolarsToSell"] = wallet["dolars"]
        elif operation == "Sell":
            self.response["operation"] = operation
            self.response["cryptoToSell"] = wallet["crypto"]

    def getMarketTendency(self):
        if self.currentPrice >= self.indicators.EMA200:
            return "Bull"
        return "Bear"

    def executeBear(self, wallet):
        if self.lastOpenTrend == "Bull":
            self.closeBearTrade(wallet)
        elif self.lastOpenTrend == "Bear":
            self.openBearTrade(wallet)
    
    def closeBearTrade(self, wallet):        
        shouldCloseTrade = self.isBullEnterCriteriaMet()
        if not shouldCloseTrade:
            return
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.updateLastIndicators()
        self.lastOpenTrend = "Bear"
        self.isTradeOpen = False
        self.resetTradeParams()

    def openBearTrade(self, wallet):
        shouldOpen = self.isBearEnterCriteriaMet()
        if not shouldOpen:
            return
        sellPrice = self.currentPrice
        self.stopLoss = self.indicators.maximalHighestPrice + self.kBear* self.indicators.ATR
        self.takeProfitPrice = (1 + self.gammaBear) * sellPrice - self.gammaBear * self.stopLoss
        self.provideTradeInformation(wallet,  operation = "Sell")
        self.lastOpenTrend = "Bear"
        self.isTradeOpen = True
        self.updateLastIndicators()
                
    def executeBull(self, wallet):
        if self.lastOpenTrend == "Bull":
            self.openBullTrade(wallet)
        elif self.lastOpenTrend == "Bear":
            self.closeBullTrade(wallet)
        
    def openBullTrade(self, wallet):
        shouldOpen = self.isBullEnterCriteriaMet()
        if not shouldOpen:
            return
        buyPrice = self.currentPrice
        self.stopLoss = self.indicators.minimalLowestPrice - self.kBull *  self.indicators.ATR
        self.takeProfitPrice = (1 + self.gammaBull) * buyPrice - self.gammaBull * self.stopLoss
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.lastOpenTrend = "Bull"
        self.isTradeOpen = True
        self.updateLastIndicators()

    def closeBullTrade(self, wallet):
        shouldCloseTrade = self.isBearEnterCriteriaMet()
        if not shouldCloseTrade:
            return
        self.provideTradeInformation(wallet,  operation = "Sell")
        self.updateLastIndicators()
        self.lastOpenTrend = "Bull"
        self.isTradeOpen = False
        self.resetTradeParams()

    def isBearEnterCriteriaMet(self):
        bearLimit = 80
        stochasticAproved = False
        macdAproved = False

        if self.stopLoss != None:
            if self.currentPrice <= self.stopLoss:
                return True
        for index, currentValue in enumerate(self.indicators.stochastic_7):
            if index == 0:
                continue
            lastValue = self.indicators.stochastic_7[index-1]
            if lastValue > bearLimit and currentValue <= bearLimit:
                stochasticAproved = True
        macdWasOverSignal = self.lastMACD > self.lastSignal
        macdIsUnderSignal = self.indicators.MACD < self.indicators.signal
        macdAproved = macdWasOverSignal and macdIsUnderSignal

        if stochasticAproved and macdAproved:
            return True
        return False

    def isBullEnterCriteriaMet(self):
            bullLimit = 20
            stochasticAproved = False
            macdAproved = False
         
            if self.stopLoss != None:
                if self.currentPrice >= self.stopLoss:
                    return True
            for index, currentValue in enumerate(self.indicators.stochastic_7):
                if index == 0:
                    continue
                lastValue = self.indicators.stochastic_7[index-1]
                if lastValue < bullLimit and currentValue >= bullLimit:
                    stochasticAproved = True
            macdWasUnderSignal = self.lastMACD < self.lastSignal
            macdIsOverSignal = self.indicators.MACD > self.indicators.signal
            macdAproved = macdWasUnderSignal and macdIsOverSignal

            if stochasticAproved and macdAproved:
                return True
            return False
 
    def resetTradeParams(self):
        self.stopLoss = None
        self.takeProfitPrice = None
    
    def resetEnvironment(self):
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastMACD = None
        self.lastSignal = None
        self.lastOpenTrend = None
        self.stopLoss = None 
        self.takeProfitPrice = None
        self.currentPrice = None
        self.indicators = None
    