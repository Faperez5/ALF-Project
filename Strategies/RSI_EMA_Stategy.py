class RSI_EMA_Stategy:

    def __init__(self):
        self.lowerBoundRSI = 48
        self.upperBoundRSI = 52
        self.hasAlreadyBought = False
        self.EMA10WasUnderEMA20 = False
        self.codeName = "RSI + EMA_10_20"

    def shouldItBuy(self,indicators, price = None):
        if self.hasAlreadyBought:
            return False
        EMA10IsOverEMA20 = indicators.EMA10 > indicators.EMA20
        if indicators.RSI >= self.lowerBoundRSI and indicators.RSI <= self.upperBoundRSI:
            self.EMA10WasUnderEMA20 = not EMA10IsOverEMA20
            return False
        if EMA10IsOverEMA20 and self.EMA10WasUnderEMA20:
            return True
        self.EMA10WasUnderEMA20 = not EMA10IsOverEMA20
        return False

    def shouldItSell(self,indicators, price = None):
        if not self.hasAlreadyBought:
            return False
        EMA10IsUnderEMA20 = indicators.EMA10 < indicators.EMA20
        if indicators.RSI >= self.lowerBoundRSI and indicators.RSI <= self.upperBoundRSI:
            self.EMA10WasUnderEMA20 = EMA10IsUnderEMA20
            return False
        if EMA10IsUnderEMA20 and not self.EMA10WasUnderEMA20:
            return True
        self.EMA10WasUnderEMA20 = EMA10IsUnderEMA20
        return False

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - indicators.ATR
        return price <= stopLoss
