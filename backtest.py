from MomentumStategy import MomentumStategy
import matplotlib.pyplot as plt
import pandas as pd
import math
import random

class Backtest:
    
    def __init__(self):
        self.strategy = MomentumStategy()
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.profits = []
        self.backtestDataFrame = pd.DataFrame(columns = ['iteration', 'closingPrice', 'RSI'
                                                        'dolars', 'crypto', 
                                                        'wealthInDolars'])
    
    def setInitialClosingPrices(self):
        self.strategy.marketInformation.closingPrices = pd.DataFrame(columns=["date"])

    def resetCurrency(self):
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.strategy.hasAlreadyBought = False

    def executeSingleBacktest(self, closingPrices):
        iteration = 1
        self.setInitialClosingPrices()
        for newPrice in closingPrices:
            self.strategy.marketInformation.addNewClosingPrice(newPrice)
            if len(self.strategy.marketInformation.closingPrices.index) <= self.strategy.RSIPeriodsConsidered:
                continue
            self.executeStrategy(newPrice)
            self.wealthInDolars = self.dolarsAvailable + self.cryptoAvailable * newPrice
            tradeInformation = [iteration , newPrice, self.dolarsAvailable, self.cryptoAvailable,self.wealthInDolars]
            self.backtestDataFrame.loc[len(self.backtestDataFrame.index)] = tradeInformation
            iteration += 1
        
    def executeStrategy(self,closingPrice):
        self.strategy.updateRSI()
        #print("Date {} -- Price = {} - RSI = {}".format(index,closingPrice,self.strategy.RSI))
        self.tryToBuy(closingPrice)
        self.tryToSell(closingPrice)
        

    def tryToBuy(self,closingPrice):
        if self.strategy.shouldItBuy() == True and self.strategy.hasAlreadyBought == False:
            self.cryptoAvailable = self.dolarsAvailable / closingPrice
            self.dolarsAvailable = 0
            self.strategy.hasAlreadyBought = True

    def tryToSell(self,closingPrice):
        if self.strategy.shouldItSell() == True and self.strategy.hasAlreadyBought == True:
            self.dolarsAvailable = closingPrice * self.cryptoAvailable
            self.cryptoAvailable = 0
            self.strategy.hasAlreadyBought = False
    
    def executeHistoricalBacktest(self, daysToAnalize):
        print("Executing historical backtest for {} days".format(daysToAnalize))
        for day in range(daysToAnalize):
            self.resetCurrency()
            startDate = "{} days ago".format(day + 2)
            endDate =  "{} days ago".format(day + 1)
            prices, hoursOfTrading = self.strategy.marketInformation.getClosingPricesBetweenDates(startDate, endDate)
            self.executeSingleBacktest(prices)
            self.profits.append(self.wealthInDolars-100)
            profit = round(self.wealthInDolars-100,2)
            tradingTime = round(hoursOfTrading,2)
            print("Day {} - Profits = {} % - Trading Time = {} hours".format(day+1, profit, tradingTime ))

    def plotProfits(self):
        _ , ax = plt.subplots()
        ax.boxplot(x = self.profits, showmeans = True, labels = ['Momentum Strategy'])
        plt.scatter(x = [1+ (random.random()-0.5)*0.05 for _ in self.profits], y = self.profits , alpha = 0.6, s = 20)
        plt.ylabel("Profits % over initial investment")
        plt.show()



backtest = Backtest()
backtest.executeHistoricalBacktest(daysToAnalize = 20)
backtest.plotProfits()