class EMA_TakeProfit:

    def __init__(self, gamma):
        self.gamma = gamma
        self.hasAlreadyBought = False
        self.EMA10WasUnderEMA20 = False
        self.stopLoss = None 
        self.targetPrice = None
        self.buyPrice = float('inf')
        self.codeName = "EMA_TakeProfit_" + str(gamma)

    def shouldItBuy(self,indicators, price):
        if self.hasAlreadyBought:
            return False

        EMA10IsOverEMA20 = indicators.EMA10 > indicators.EMA20

        if EMA10IsOverEMA20 and self.EMA10WasUnderEMA20:
            self.buyPrice = price
            self.stopLoss = indicators.minimalLowestPrice - indicators.ATR
            self.targetPrice = (1 + self.gamma) *price - self.gamma * self.stopLoss
            return True

        self.EMA10WasUnderEMA20 = not EMA10IsOverEMA20
        return False

    def shouldItSell(self,indicators,price):

        if not self.hasAlreadyBought:
            return False

        if price >= self.targetPrice:
            self.buyPrice = float('inf')
            self.stopLoss = None
            self.targetPrice = None
            return True

        return False

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - indicators.ATR
        return price <= stopLoss
