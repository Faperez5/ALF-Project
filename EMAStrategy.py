class TendencyEMAStategy:

    def __init__(self):
        self.lowerBoundATR = 0.06
        self.hasAlreadyBought = False

    def shouldItBuy(self,indicators):
        if self.hasAlreadyBought:
            return False
        if indicators.EMA10 >= indicators.EMA20:
            return False
        if indicators.ATR <= self.lowerBoundATR:
            return False

        return True

    def shouldItSell(self,indicators):
        if not self.hasAlreadyBought:
            return False
        if indicators.EMA10 < indicators.EMA20:
            return False
        if indicators.ATR <= self.lowerBoundATR:
            return False

        return True

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - 2*indicators.ATR
        return price <= stopLoss
