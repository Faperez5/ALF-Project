class IndicatorsManager:

    def __init__(self,marketInformation):
        self.RSIPeriodsConsidered = 14
        self.marketInformation = marketInformation
        self.RSI = self.calculateRSI(self.marketInformation.closingPrices)

    def updateRSI(self,recentPrices):
        newRSI = self.calculateRSI(recentPrices)
        self.RSI = newRSI

    def calculateRSI(self,recentPrices):
        differenceBetweenPrices = recentPrices.diff()[-self.RSIPeriodsConsidered:]
        positiveDiffernece = differenceBetweenPrices.clip(lower = 0)
        negativeDifference = -1*differenceBetweenPrices.clip(upper = 0)
        upMovingAverage = positiveDiffernece.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        downMovingAverage = negativeDifference.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        rs = upMovingAverage / downMovingAverage
        rsi = 100 - 100 / (1 + rs)
        return rsi[-1:].values[0]