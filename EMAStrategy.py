class TendencyEMAStategy:

    def __init__(self):
        self.lowerBoundATR = 0.06 # Revisar con team
        self.lowerBoundRSI = 48
        self.upperBoundRSI = 52
        self.hasAlreadyBought = False
        self.codeName = "EMA_10_20"

    def shouldItBuy(self,indicators):
        if self.hasAlreadyBought:
            return False
        if indicators.EMA10 >= indicators.EMA20:
            return False
        if indicators.RSI >= self.lowerBoundRSI and indicators.RSI <= self.upperBoundRSI:
            return False

        return True

    def shouldItSell(self,indicators):
        if not self.hasAlreadyBought:
            return False
        if indicators.EMA10 < indicators.EMA20:
            return False
        if indicators.RSI >= self.lowerBoundRSI and indicators.RSI <= self.upperBoundRSI:
            return False
            
        return True

    def isPriceUnderStopLoss(self,price,indicators):
        stopLoss = indicators.minimalLowestPrice - 2*indicators.ATR
        return price <= stopLoss
