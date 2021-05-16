class RSI_Stategy:

    def __init__(self,LowerRSI,UpperRSI):
        self.hasAlreadyBought = False
        self.rsiUpperLimit = UpperRSI
        self.rsiLowerLimit = LowerRSI
        self.codeName = "Momentum_RSI_"+str(LowerRSI)+"-"+str(UpperRSI)

    def shouldItBuy(self,indicators, price = None):
        if indicators.RSI < self.rsiLowerLimit and self.hasAlreadyBought == False:
            return True
        return False

    def shouldItSell(self,indicators, price = None):
        if indicators.RSI > self.rsiUpperLimit and self.hasAlreadyBought == True:
            return True
        return False
    
    def isPriceUnderStopLoss(self,price,indicators):
        return False


    
    


    




