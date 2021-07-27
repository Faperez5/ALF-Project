class Adaptative_Stochastic:

    def __init__(self, NBull, NBear, MBull, MBear):
        self.NBull = NBull
        self.NBear = NBear
        self.MBull = MBull
        self.MBear = MBear
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastMACD = None
        self.lastSignal = None
        self.lastOpenTrend = None
        self.stopLoss = None
        self.step =  None
        self.currentPrice = None
        self.takeProfitPrice = None
        self.indicators = None
        self.codeName = "AdaptStoch_{}_{}_{}_{}".format(NBull,NBear,MBull,MBear)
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
        self.updateLastIndicators()
        self.isFirstTrade = False
    
    def getCurrencyFromWallet(self,wallet):
        if wallet["dolars"] <= 5 :
            return "crypto"
        return "dolars"

    def updateLastIndicators(self):
        self.lastMACD = self.indicators.MACD
        self.lastSignal = self.indicators.signal

    def manageOpenTrade(self, wallet):
        shouldCloseTrade = self.isExitCriteriaMet(self.lastOpenTrend)
        currentTendency = self.getCurrentTendency()
        if not shouldCloseTrade:
            if self.priceExceedsStep(currentTendency):
                self.updateStopandStep(currentTendency)
                return
        if self.lastOpenTrend == "Bull":
            self.provideTradeInformation(wallet,  operation = "Sell")
        elif self.lastOpenTrend == "Bear":
            self.provideTradeInformation(wallet,  operation = "Buy")

        self.updateLastIndicators()
        self.isTradeOpen = False
        self.resetTradeParams()
    
    def isExitCriteriaMet(self,trend):

        stopLossIsActivated = self.priceBeatsStopLoss(trend)
        if stopLossIsActivated :
            self.takeProfitPrice = self.step
            return True
        return False

    def priceBeatsStopLoss(self,trend):
        if trend == 'Bull' :
            if self.currentPrice <= self.stopLoss:
                self.isTradeOpen = False
                return True
        elif trend == 'Bear':
            if self.currentPrice >= self.stopLoss:
                self.isTradeOpen = False
                return True
        return False

    def priceExceedsStep(self,trend):
        if trend == 'Bull':
            if self.currentPrice >= self.step:
                return True
        elif trend == 'Bear':
            if self.currentPrice <= self.step:
                return True
             
    def updateStopandStep(self,tendency):
        if tendency == 'Bear':
            self.stopLoss = self.currentPrice + self.NBear * self.indicators.ATR 
            self.step = self.currentPrice - self.MBear*self.indicators.ATR
        else:
            self.stopLoss = self.currentPrice - self.NBull * self.indicators.ATR 
            self.step = self.currentPrice + self.MBull*self.indicators.ATR
    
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

    def getCurrentTendency(self):
        if self.stopLoss < self.step:
            return "Bull"
        elif self.stopLoss > self.step:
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
        self.resetTradeParams()
        self.stopLoss = self.currentPrice - self.NBear * self.indicators.ATR
        self.isTradeOpen = False
        

    def openBearTrade(self, wallet):
        shouldOpen = self.isBearEnterCriteriaMet()
        if not shouldOpen:
            return 
        self.updateStopandStep('Bear')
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
        self.updateStopandStep('Bull') 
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
        self.resetTradeParams()
        self.stopLoss = self.currentPrice + self.NBull * self.indicators.ATR
        self.isTradeOpen = False

    def isBearEnterCriteriaMet(self):
        bearLimit = 80
        stochasticAproved = False
        macdAproved = False

        if self.isStopLossSet():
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
     
        if self.isStopLossSet():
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

    def isStopLossSet(self):
        if self.stopLoss != None:
            return True
        else:
            return False

    def resetTradeParams(self):
        self.stopLoss = None
        self.step = None
    
    def resetEnvironment(self):
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastMACD = None
        self.lastSignal = None
        self.lastOpenTrend = None
        self.stopLoss = None
        self.step =  None
        self.currentPrice = None
        self.indicators = None

