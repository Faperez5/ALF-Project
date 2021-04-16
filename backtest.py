from MomentumStategy import MomentumStategy
from MarketInformation import MarketInformation
from InputInformation import InputInformation
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import math
import random
import json

class Backtest:
    
    def __init__(self):
        self.inputInformation = InputInformation() 
        self.strategy = MomentumStategy()
        self.MarketInformation=MarketInformation()
        self.closingPrices = pd.DataFrame()
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.profits = []
        self.dayprices= pd.DataFrame()
        self.backtestDataFrame = pd.DataFrame(columns = ['iteration', 'closingPrice', 'RSI'
                                                        'dolars', 'crypto', 
                                                        'wealthInDolars'])

    def executeSingleBacktest(self):
        iteration = 0
        for data_with_history in self.dayprices[self.strategy.RSIPeriodsConsidered:]:
            initial_min = iteration
            final_min = self.strategy.RSIPeriodsConsidered + iteration
            self.minuteprices = self.dayprices[initial_min:final_min]
            self.executeStrategy(self.minuteprices)
            newPrice = data_with_history
            self.wealthInDolars = self.dolarsAvailable + self.cryptoAvailable * newPrice
            #tradeInformation = [iteration , newPrice, self.dolarsAvailable, self.cryptoAvailable,self.wealthInDolars]
            #self.backtestDataFrame.loc[len(self.backtestDataFrame.index)] = tradeInformation
            iteration += 1

    def executeStrategy(self,closingPrices):
        self.strategy.updateRSI(closingPrices)
        #print("Date {} -- Price = {} - RSI = {}".format(index,closingPrice,self.strategy.RSI))
        self.tryToBuy(closingPrices[-1:].values[0])
        self.tryToSell(closingPrices[-1:].values[0])
        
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
    
    def netprofit(self):
        self.profits.append(self.wealthInDolars-100)


    def executeHistoricalBacktestForDifferentCrypto(self, cryptoList):
        experimentInfo = {}
        for crypto in cryptoList:
            self.profits = []
            self.inputInformation.coinSymbol = crypto
            self.executeHistoricalBacktest()
            experimentInfo[crypto] = self.profits
        with open('backtestResult.json', 'w') as outfile:
            json.dump(experimentInfo, outfile)
    
    def executeHistoricalBacktest(self):
        crypto = self.inputInformation.coinSymbol
        self.closingPrices=self.MarketInformation.getClosingPricesBetweenDates(crypto.upper())
        print("\nExecuting historical backtest on {}".format(crypto))
        daysToAnalize = self.inputInformation.daysToAnalize
        for day in range(daysToAnalize):
            self.resetCurrency()
            self.dayprices = self.closingPrices[1440*day:1440*(day+1)]
            self.executeSingleBacktest()
            self.netprofit()
            profit = round(self.wealthInDolars-100,2)
            print("\tDay {} - Profits = {} % ".format(day+1, profit))
    
    def plotProfits(self):
        with open('backtestResult.json') as json_file:
            profits = json.load(json_file)
        self.plotOverallProfits(profits,cryptoList)
        self.plotBoxplotProfits(profits)
    
    def plotOverallProfits(self,profits,cryptoList):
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
        plt.legend(labels = list(map(str.upper,cryptoList)))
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
cryptoList = ['ethusdt','adausdt','btcusdt','dogeusdt']
backtest.executeHistoricalBacktestForDifferentCrypto(cryptoList)
backtest.plotProfits()