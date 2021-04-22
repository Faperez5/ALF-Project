class MomentumStategy:

    def __init__(self,LowerRSI,UpperRSI):
        
        self.hasAlreadyBought = False
        self.RSIUpperLimit = UpperRSI
        self.RSILowerLimit = LowerRSI
        self.codeName = "MS"+str(LowerRSI)+"-"+str(UpperRSI)

    def shouldItBuy(self,indicators):
        if indicators.RSI < self.RSILowerLimit and self.hasAlreadyBought == False:
            return True
        return False

    def shouldItSell(self,indicators):
        if indicators.RSI > self.RSIUpperLimit and self.hasAlreadyBought == True:
            return True
        return False


    
    


    




