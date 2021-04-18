class MomentumStategy:

    def __init__(self):
        
        self.hasAlreadyBought = False
        self.RSIUpperLimit = 70
        self.RSILowerLimit = 30

    def shouldItBuy(self,indicators):
        if indicators.RSI < self.RSILowerLimit and self.hasAlreadyBought == False:
            return True
        return False

    def shouldItSell(self,indicators):
        if indicators.RSI > self.RSIUpperLimit and self.hasAlreadyBought == True:
            return True
        return False


    
    


    




