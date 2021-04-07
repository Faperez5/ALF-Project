from MomentumStategy import MomentumStategy
import matplotlib.pyplot as plt
import pandas as pd
import math
import random
import json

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
    
    def setInitialClosingPrices(self):
        self.strategy.marketInformation.closingPrices = pd.DataFrame(columns=["date"])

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
     
    def resetCurrency(self):
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.strategy.hasAlreadyBought = False

    def executeHistoricalBacktestForDifferentCrypto(self, cryptoList, daysToAnalize):
        experimentInfo = {}
        for crypto in cryptoList:
            self.profits = []
            self.strategy.marketInformation.inputInformation.coinSymbol = crypto
            self.executeHistoricalBacktest(daysToAnalize)
            experimentInfo[crypto] = self.profits
        with open('backtestResult.json', 'w') as outfile:
            json.dump(experimentInfo, outfile)
    
    def executeHistoricalBacktest(self, daysToAnalize):
        crypto = self.strategy.marketInformation.inputInformation.coinSymbol
        print("\nExecuting historical backtest for {} days on {}".format(daysToAnalize, crypto))
        for day in range(daysToAnalize):
            self.resetCurrency()
            startDate = "{} days ago".format(day + 2)
            endDate =  "{} days ago".format(day + 1)
            prices, hoursOfTrading = self.strategy.marketInformation.getClosingPricesBetweenDates(startDate, endDate)
            self.executeSingleBacktest(prices)
            self.profits.append(self.wealthInDolars-100)
            profit = round(self.wealthInDolars-100,2)
            tradingTime = round(hoursOfTrading,2)
            print("\tDay {} - Profits = {} % - Trading Time = {} hours".format(day+1, profit, tradingTime ))
    
    def plotProfits(self):
        with open('backtestResult.json') as json_file:
            profits = json.load(json_file)
        self.plotOverallProfits(profits)
        self.plotBoxplotProfits(profits)
    
    def plotOverallProfits(self,profits):
        print("\nOverall profits")
        for coin,profits in profits.items():
            cumulativeProfit = 1
            wealth = [cumulativeProfit]
            for profit in profits:
                cumulativeProfit  = cumulativeProfit*(1+profit/100)
                wealth.append(100*(cumulativeProfit-1))
            cumulativeProfit -= 1
            print("\t {}: {} %".format(coin,cumulativeProfit*100))
            plt.plot(wealth)
        plt.ylabel("Revenue over initial investment [%]")
        plt.xlabel("Days")
        plt.title("Overall profits using Momentum Strategy")
        plt.legend(labels = ['ETH','ADA','BTC','DOGE'])
        plt.show()
    
    def plotBoxplotProfits(self,profits):
        _ , ax = plt.subplots()
        boxplot = ax.boxplot(x = list(profits.values()), showmeans = True, showfliers = False, meanline = True, labels = ['ETH','ADA','BTC','DOGE'])
        coinCount = 1
        for profitsValues in profits.values():
            profitList = list(profitsValues)
            plt.scatter(x = [coinCount+ (random.random()-0.5)*0.05 for _ in profitList], y = profitList , alpha = 0.4, s = 15)
            coinCount += 1
        plt.ylabel("Profits over initial investment [%]")
        plt.xlabel("Crypto currency")
        plt.title("Profits using Momentum Strategy")
        plt.legend([boxplot['medians'][0], boxplot['means'][0]], ['Median', 'Mean'])
        plt.show()

backtest = Backtest()
crytpoList = ['ethusdt','adausdt','btcusdt','dogeusdt']
backtest.executeHistoricalBacktestForDifferentCrypto(crytpoList, daysToAnalize = 30)
backtest.plotProfits()