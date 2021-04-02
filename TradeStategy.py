
class TradeStategy:

    def __init__(self,binancePriceManager):
        self.binancePriceManager = binancePriceManager
        self.conectionManager = self.binancePriceManager.conectionManager
        self.closingPrices = self.binancePriceManager.closingPrices
        self.RSIUpperLimit = 70
        self.RSILowerLimit = 30
        self.RSIPeriodsConsidered = 14

    @property
    def RSI(self):
        return self.calculateRSI()

    def calculateRSI(self):
        safetyBond = 20
        delta = self.closingPrices.diff()[-self.RSIPeriodsConsidered-safetyBond :]
        up = delta.clip(lower = 0)
        down = -1*delta.clip(upper = 0)
        ema_up = up.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        ema_down = down.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        rs = ema_up / ema_down
        rsi = 100 - 100 / (1 + rs)
        return rsi[-1]

    def shouldItBuy(self):
        if self.RSI < self.RSILowerLimit:
            return True
        return False

    def shouldItSell(self):
        if self.RSI > self.RSIUpperLimit:
            return True
        return False
    

    




