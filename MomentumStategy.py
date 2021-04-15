class MomentumStategy:

    def __init__(self):
        
        self.hasAlreadyBought = False
        self.RSIUpperLimit = 70
        self.RSILowerLimit = 30
        self.RSIPeriodsConsidered = 14
        self.RSI = -1
        
    def updateRSI(self,marketInformation):
        newRSI =  self.calculateRSI(marketInformation)
        self.RSI = newRSI

    def calculateRSI(self,marketInformation):
        delta = marketInformation.diff()[-self.RSIPeriodsConsidered:]
        up = delta.clip(lower = 0)
        down = -1*delta.clip(upper = 0)
        ema_up = up.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        ema_down = down.ewm(com = self.RSIPeriodsConsidered, adjust = False).mean()
        rs = ema_up / ema_down
        rsi = 100 - 100 / (1 + rs)
        return rsi[-1:].values[0]

    def shouldItBuy(self):
        if self.RSI < self.RSILowerLimit and self.hasAlreadyBought == False:
            return True
        return False

    def shouldItSell(self):
        if self.RSI > self.RSIUpperLimit and self.hasAlreadyBought == True:
            return True
        return False
    
    


    




