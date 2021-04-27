class MomentumStategy:

    def __init__(self,LowerRSI,UpperRSI):
        self.minDollarsToTrade = 10
        self.hasAlreadyBought = False
        self.rsiUpperLimit = UpperRSI
        self.rsiLowerLimit = LowerRSI
        self.codeName = "MS_"+str(LowerRSI)+"-"+str(UpperRSI)

    def shouldItBuy(self,indicators):
        if indicators.RSI < self.rsiLowerLimit and self.hasAlreadyBought == False:
            return True
        return False

    def shouldItSell(self,indicators):
        if indicators.RSI > self.rsiUpperLimit and self.hasAlreadyBought == True:
            return True
        return False
    
    def isPriceUnderStopLoss(self,price,indicators):
        return False


    
    


    




