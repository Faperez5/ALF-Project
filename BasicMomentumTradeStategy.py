
class BasicMomentumTradeStategy:

    def __init__(self,binancePriceManager):
        self.binancePriceManager = binancePriceManager
        self.conectionManager = self.binancePriceManager.conectionManager
        self.closingPrices = self.binancePriceManager.closingPrices
        self.hasAlreadyBought = False
        self.RSIUpperLimit = 70
        self.RSILowerLimit = 30
        self.RSIPeriodsConsidered = 14
        self.RSI = -1
        self.updateRSI()

    def updateRSI(self):
        newRSI =  self.calculateRSI()
        self.RSI = newRSI

    def calculateRSI(self):
        safetyBond = 20
        delta = self.closingPrices.diff()[-self.RSIPeriodsConsidered-safetyBond :]
        up = delta.clip(lower = 0)
        down = -1*delta.clip(upper = 0)
        ema_up = up.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        ema_down = down.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        rs = ema_up / ema_down
        rsi = 100 - 100 / (1 + rs)
        return rsi.iloc[[-1]].values[0][0]

    def shouldItBuy(self):
        if self.RSI < self.RSILowerLimit:
            return True
        return False

    def shouldItSell(self):
        if self.RSI > self.RSIUpperLimit:
            return True
        return False
    
    def manageNewCandle(self,newCandle):
        candelIsClosed = newCandle['x']
        if candelIsClosed == True :
            closePrice = float(newCandle['c'])
            self.binancePriceManager.addNewClosingPrice(closePrice)
            self.updateRSI()
    

    




