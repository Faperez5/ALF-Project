class EMA_Stategy:

    def __init__(self):
        self.hasAlreadyBought = False
        self.EMA10WasUnderEMA20 = False
        self.stopLoss = None 
        self.targetPrice = None
        self.buyPrice = float('inf')
        self.codeName = "EMA_10_20"

    def shouldItBuy(self,indicators, price):
        if self.hasAlreadyBought:
            return False

        EMA10IsOverEMA20 = indicators.EMA10 > indicators.EMA20

        if EMA10IsOverEMA20 and self.EMA10WasUnderEMA20:
            self.buyPrice = price
            self.stopLoss = indicators.minimalLowestPrice - indicators.ATR
            #self.targetPrice = 1.01 * price 
            self.targetPrice = 2.5 * price - 1.5 * self.stopLoss
            return True

        self.EMA10WasUnderEMA20 = not EMA10IsOverEMA20
        return False

    def shouldItSell(self,indicators,price):
        if not self.hasAlreadyBought:
            return False

        EMA10IsUnderEMA20 = indicators.EMA10 < indicators.EMA20

        if price < self.targetPrice:
            return False

        if EMA10IsUnderEMA20 and not self.EMA10WasUnderEMA20:
            self.buyPrice = float('inf')
            self.stopLoss = None
            self.targetPrice = None
            return True

        self.EMA10WasUnderEMA20 = EMA10IsUnderEMA20
        return False

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - indicators.ATR
        return price <= stopLoss
        
