from MomentumStategy import MomentumStategy
import pandas as pd

class Backtest:
    
    def __init__(self):
        self.strategy = MomentumStategy()
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.backtestDataFrame = pd.DataFrame(columns = ['date', 'closingPrice', 'RSI'
                                                        'dolars', 'crypto', 
                                                        'wealthInDolars'])
        self.setInitialClosingPrices()
    
    def setInitialClosingPrices(self):
        self.strategy.marketInformation.closingPrices = pd.DataFrame(columns=["date"])
        
    def execute(self):
        for index, row in self.strategy.marketInformation.historicalData.iterrows():
            closingPrice = float(row["close"])
            self.strategy.marketInformation.addNewClosingPrice(closingPrice)
            if len(self.strategy.marketInformation.closingPrices.index) <= self.strategy.RSIPeriodsConsidered:
                continue
            self.executeStrategy(closingPrice)
            wealthInDolars = self.dolarsAvailable + self.cryptoAvailable * closingPrice
            tradeInformation = [index , closingPrice, self.dolarsAvailable, self.cryptoAvailable,wealthInDolars]
            self.backtestDataFrame.loc[len(self.backtestDataFrame.index)] = tradeInformation
        
    def executeStrategy(self,closingPrice):
        self.strategy.updateRSI()
        #print("Date {} -- Price = {} - RSI = {}".format(index,closingPrice,self.strategy.RSI))
        self.tryToBuy(closingPrice)
        self.tryToSell(closingPrice)
        

    def tryToBuy(self,closingPrice):
        if self.strategy.shouldItBuy() == True and self.strategy.hasAlreadyBought == False:
            #print("##### Comprar ######")
            self.cryptoAvailable = self.dolarsAvailable / closingPrice
            self.dolarsAvailable = 0
            self.strategy.hasAlreadyBought = True

    def tryToSell(self,closingPrice):
        if self.strategy.shouldItSell() == True and self.strategy.hasAlreadyBought == True:
            #print("##### Vender ######")
            self.dolarsAvailable = closingPrice * self.cryptoAvailable
            self.cryptoAvailable = 0
            self.strategy.hasAlreadyBought = False

backtest = Backtest()
backtest.execute()
print(backtest.backtestDataFrame)
