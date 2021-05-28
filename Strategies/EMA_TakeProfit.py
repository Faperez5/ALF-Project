class EMA_TakeProfit:

    def __init__(self, gamma):
        self.gamma = gamma
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastOpenTendency = None
        self.stopLoss = None 
        self.takeProfitPrice = None
        self.currentPrice = None
        self.indicators = None
        self.codeName = "EMA_TakeProfit_{}".format(gamma)
        self.response = {}
    
    def __str__(self):
        output = "_______________\n"
        output += self.codeName
        output += "\nEs primer trade: " + str(self.isFirstTrade)
        output += "\nHay trade abierto: " + str(self.isTradeOpen)
        output += "\nÚltima tendencia al abrir: " + str(self.lastOpenTendency)
        output += "\nStopLoss: " + str(self.stopLoss)
        output += "\nTakeProfitProfit: " + str(self.takeProfitPrice)
        return output
    
    def execute(self, indicators, price, wallet):
        self.indicators = indicators
        self.currentPrice = price
        self.resetResponse()
        if self.isFirstTrade:
            self.manageFirstTrade(wallet)
                
        if self.isTradeOpen:
            self.manageOpenTrade(wallet)

        else:
            currentTendency = self.getMarketTendency()
            if currentTendency == "Bear":
                self.executeBear(wallet)
            elif currentTendency == "Bull":
                self.executeBull(wallet)
        self.updateLastEMAs()
        return self.response

    def resetResponse(self):
        self.response = {"trade": False , "operation": None, "dolarsToBuy": 0 , "dolarsToSell": 0, "cryptoToBuy": 0, "cryptoToSell": 0}

    def manageFirstTrade(self, wallet):
        currentCurrency = self.getCurrencyFromWallet(wallet)
        if currentCurrency == "dolars":
            self.lastOpenTendency = "Bull"
        else:
            self.lastOpenTendency = "Bear"
        self.isTradeOpen = False
        self.updateLastEMAs()
        self.isFirstTrade = False
    
    def getCurrencyFromWallet(self,wallet):
        if wallet["dolars"] == 0 :
            return "crypto"
        return "dolars"

    def updateLastEMAs(self):
        self.lastEMA10 = self.indicators.EMA10
        self.lastEMA20 = self.indicators.EMA20

    def manageOpenTrade(self, wallet):
        shouldCloseTrade = self.priceBeatsStopLoss() or self.priceBeatsTakeProfitPrice()
        if not shouldCloseTrade:
            return
        if self.lastOpenTendency == "Bull":
            self.provideTradeInformation(wallet,  operation = "Sell")
        elif self.lastOpenTendency == "Bear":
            print("manageOpenTrade")
            self.provideTradeInformation(wallet,  operation = "Buy")

        self.updateLastEMAs()
        self.isTradeOpen = False
        self.resetTradeParams()
    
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
        if self.lastOpenTendency == "Bull":
            self.closeBearTrade(wallet)
        elif self.lastOpenTendency == "Bear":
            self.openBearTrade(wallet)
    
    def closeBearTrade(self, wallet):
        EMA10IsOverEMA20 = self.indicators.EMA10 > self.indicators.EMA20
        EMA10WasUnderEMA20 = self.lastEMA20 > self.lastEMA10
        shouldCloseTrade = EMA10IsOverEMA20 and EMA10WasUnderEMA20
        if not shouldCloseTrade:
            return
        print("closeBearTrade")
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.updateLastEMAs()
        self.lastOpenTendency = "Bear"
        self.resetTradeParams()
    
    def openBearTrade(self, wallet):
        EMA10IsUnderEMA20 = self.indicators.EMA10 < self.indicators.EMA20
        EMA10WasOverEMA20 = self.lastEMA20 < self.lastEMA10
        shouldOpen = EMA10IsUnderEMA20 and EMA10WasOverEMA20
        if not shouldOpen:
            return
        sellPrice = self.currentPrice
        self.stopLoss = self.indicators.maximalHighestPrice + self.indicators.ATR
        self.takeProfitPrice = (1 + self.gamma) * sellPrice - self.gamma * self.stopLoss
        self.provideTradeInformation(wallet,  operation = "Sell")
        self.lastOpenTendency = "Bear"
        self.isTradeOpen = True
        self.updateLastEMAs()
                
    def executeBull(self, wallet):
        if self.lastOpenTendency == "Bull":
            self.openBullTrade(wallet)
        elif self.lastOpenTendency == "Bear":
            self.closeBullTrade(wallet)
        
    def openBullTrade(self, wallet):
        
        EMA10IsOverEMA20 = self.indicators.EMA10 > self.indicators.EMA20
        EMA10WasUnderEMA20 = self.lastEMA20 > self.lastEMA10
        shouldOpen = EMA10IsOverEMA20 and EMA10WasUnderEMA20
        
        if not shouldOpen:
            return
        print("openBullTrade")
        buyPrice = self.currentPrice
        self.stopLoss = self.indicators.minimalLowestPrice - self.indicators.ATR
        self.takeProfitPrice = (1 + self.gamma) * buyPrice - self.gamma * self.stopLoss
        self.provideTradeInformation(wallet,  operation = "Buy")
        self.lastOpenTendency = "Bull"
        self.isTradeOpen = True
        self.updateLastEMAs()

    def closeBullTrade(self, wallet):
        EMA10IsUnderEMA20 = self.indicators.EMA10 < self.indicators.EMA20
        EMA10WasOverEMA20 = self.lastEMA20 < self.lastEMA10
        shouldCloseTrade = EMA10IsUnderEMA20 and EMA10WasOverEMA20
        if not shouldCloseTrade:
            return
        self.provideTradeInformation(wallet,  operation = "Sell")
        self.updateLastEMAs()
        self.lastOpenTendency = "Bull"
        self.resetTradeParams()
 
    def resetTradeParams(self):
        self.stopLoss = None
        self.takeProfitPrice = None
    
    def resetEnvirment(self):
        self.isFirstTrade = True
        self.isTradeOpen = False
        self.lastEMA10 = None
        self.lastEMA20 = None
        self.lastOpenTendency = None
        self.stopLoss = None 
        self.takeProfitPrice = None
        self.currentPrice = None
    