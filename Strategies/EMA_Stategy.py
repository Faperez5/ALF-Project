class EMA_Stategy:

    def __init__(self):
        self.isTradeOpen = False
        self.EMA10WasUnderEMA20 = False
        self.stopLoss = None 
        self.targetPrice = None
        self.buyPrice = float('inf')
        self.codeName = "EMA_10_20"
        self.indicators = None
        self.currentPrice = None
        self.response = {}
    
    def execute(self, indicators, price, wallet):
        self.indicators = indicators
        self.currentPrice = price
        self.resetResponse()
        currentTendency = self.getMarketTendency()
        if currentTendency == "Bear":
            self.executeBear(wallet)
        elif currentTendency == "Bull":
            self.executeBull(wallet)
        return self.response

    def resetResponse(self):
        self.response = {"trade": False , "operation": None, "buyDolars": 0 , "sellDolars": 0, "buyCrypto": 0, "sellCrypto": 0}

    def getMarketTendency(self):
        return "Bull"

    def executeBear(self, wallet):
        return
    
    def executeBull(self, wallet):
        if self.isTradeOpen:
            self.closeBullTrade(wallet)
            return
        self.openBullTrade(wallet)

    def openBullTrade(self, wallet):
        EMA10IsOverEMA20 = self.indicators.EMA10 > self.indicators.EMA20
        if EMA10IsOverEMA20 and self.EMA10WasUnderEMA20:
            self.buyPrice = self.currentPrice
            self.stopLoss = self.indicators.minimalLowestPrice - self.indicators.ATR
            self.targetPrice = 2.5 * self.currentPrice - 1.5 * self.stopLoss
            self.provideTradeInformation(wallet,  operation = "Buy")
            return 
        self.EMA10WasUnderEMA20 = not EMA10IsOverEMA20

    def provideTradeInformation(self, wallet, operation):
        self.response["trade"] = True
        if operation == "Buy":
            self.response["operation"] = operation
            self.response["sellDolars"] = wallet["dolars"]
        elif operation == "Sell":
            self.response["operation"] = operation
            self.response["sellCrypto"] = wallet["crypto"]
        

    def closeBullTrade(self, wallet):
        if self.currentPrice < self.targetPrice:
            return 
        EMA10IsUnderEMA20 = self.indicators.EMA10 < self.indicators.EMA20
        if EMA10IsUnderEMA20 and not self.EMA10WasUnderEMA20:
            self.buyPrice = float('inf')
            self.stopLoss = None
            self.targetPrice = None
            self.provideTradeInformation(wallet,  operation = "Sell")
            return 
        self.EMA10WasUnderEMA20 = EMA10IsUnderEMA20

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - indicators.ATR
        return price <= stopLoss
    
    
    