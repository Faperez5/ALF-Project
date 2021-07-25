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
        if wallet["dolars"] == 0 :
            return "crypto"
        return "dolars"

    def updateLastIndicators(self):
        self.lastMACD = self.indicators.MACD
        self.lastSignal = self.indicators.signal

    def manageOpenTrade(self, wallet):
        shouldCloseTrade = self.isExitCriteriaMet(self.lastOpenTrend)
        if not shouldCloseTrade:
            self.priceReachStep()
            return
        if self.lastOpenTrend == "Bull":
            self.provideTradeInformation(wallet,  operation = "Sell")
        elif self.lastOpenTrend == "Bear":
            self.provideTradeInformation(wallet,  operation = "Buy")

        self.updateLastIndicators()
        self.isTradeOpen = False
        self.resetTradeParams()
    
    def isExitCriteriaMet(self,trend):

        stopLossActivated = self.priceBeatsStopLoss()
        if stopLossActivated :
            self.takeProfitPrice = self.step
            return True
        return False

    def priceBeatsStopLoss(self):

        if self.stopLoss < self.step:
            if self.currentPrice <= self.stopLoss:
                print('salida por stoploss bull')
                self.isTradeOpen = False
                return True
        else:
            if self.currentPrice >= self.stopLoss:
                print('salida por stoploss bear')
                self.isTradeOpen = False
                return True
        return False

    def priceReachStep(self):

        if self.stopLoss < self.step:
            if self.currentPrice >= self.step:
                self.updateStopStep("Bull")
        else:
            if self.currentPrice <= self.step:
                self.updateStopStep("Bear")
                
    def updateStopStep(self,tendency):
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

    def executeBear(self, wallet):
        if self.lastOpenTrend == "Bull":
            self.closeBearTrade(wallet)
        elif self.lastOpenTrend == "Bear":
            self.openBearTrade(wallet)
    
    def closeBearTrade(self, wallet):        
        shouldCloseTrade = self.isEnterCriteriaMet(trend = "Bull")
        if not shouldCloseTrade:
            return
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.updateLastIndicators()
        self.lastOpenTrend = "Bear"
        self.resetTradeParams()
        self.stopLoss = self.currentPrice - self.NBear * self.indicators.ATR
        self.isTradeOpen = False
        print('cambio tendencia a bear')
        

    def openBearTrade(self, wallet):
        shouldOpen = self.isEnterCriteriaMet(trend = "Bear")
        if not shouldOpen:
            return 
        self.updateStopStep('Bear')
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
        shouldOpen = self.isEnterCriteriaMet(trend = "Bull")
        if not shouldOpen:
            return
        self.updateStopStep('Bull') 
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.lastOpenTrend = "Bull"
        self.isTradeOpen = True
        self.updateLastIndicators()
        
    def closeBullTrade(self, wallet):
        shouldCloseTrade = self.isEnterCriteriaMet(trend = "Bear")
        if not shouldCloseTrade:
            return
        self.provideTradeInformation(wallet,  operation = "Sell")
        self.updateLastIndicators()
        self.lastOpenTrend = "Bull"
        self.resetTradeParams()
        self.stopLoss = self.currentPrice + self.NBull * self.indicators.ATR
        self.isTradeOpen = False
        print('cambio tendencia a bull')

    def isEnterCriteriaMet(self, trend):
        bullLimit = 20
        bearLimit = 80
        stochasticAproved = False
        macdAproved = False
        if trend == "Bear":
            if self.stopLoss != None:
                if self.currentPrice <= self.stopLoss:
                    print('stoploss change tendency bear')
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
        
        
        elif trend == "Bull":
            if self.stopLoss != None:
                if self.currentPrice >= self.stopLoss:
                    print('stoploss change tendency bull')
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
            print('indicator signal')
            return True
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

