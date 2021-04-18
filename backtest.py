from MomentumStategy import MomentumStategy
from MarketInformation import MarketInformation
from InputInformation import InputInformation
from IndicatorsManager import IndicatorsManager

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import math
import random
import json
import dateparser

class Backtest:
    
    def __init__(self):
        self.inputInformation = InputInformation() 
        self.strategy = MomentumStategy()
        self.marketInformation=MarketInformation()
        self.indicators = IndicatorsManager(self.marketInformation)
        self.backtestClosingPrices = pd.DataFrame()
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.profits = []
        self.daylyPrices= pd.DataFrame()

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
        self.backtestClosingPrices=self.marketInformation.getClosingPricesBetweenDates(crypto.upper())
        print("\nExecuting historical backtest on {}".format(crypto))
        deltaDates=dateparser.parse(self.inputInformation.finalDate)-dateparser.parse(self.inputInformation.initialDate)
        minuteinOneDay=1440
        for day in range(deltaDates.days):
            self.resetCurrency()            
            self.daylyPrices = self.backtestClosingPrices[minuteinOneDay*day:minuteinOneDay*(day+1)]
            self.executeSingleBacktest()
            self.calculateNetProfit()
            profit = round(self.wealthInDolars-100,2)
            print("\tDay {} - Profits = {} % ".format(day+1, profit))
    
    def calculateNetProfit(self):
        self.profits.append(self.wealthInDolars-100)

    def executeSingleBacktest(self):
        iteration = 0
        for backtestClosingPrice in self.daylyPrices[self.indicators.RSIPeriodsConsidered:]:
            initial_min = iteration
            final_min = self.indicators.RSIPeriodsConsidered + iteration
            self.minutePrices = self.daylyPrices[initial_min:final_min]
            self.executeStrategy(self.minutePrices)
            newPrice = backtestClosingPrice
            self.wealthInDolars = self.dolarsAvailable + self.cryptoAvailable * newPrice
            iteration += 1

    def executeStrategy(self,backtestClosingPrices):
        self.indicators.updateRSI(backtestClosingPrices)
        #print("-- Price = {} - RSI = {}".format(closingPrices[-1:].values[0],self.strategy.RSI))
        self.tryToBuy(backtestClosingPrices[-1:].values[0])
        self.tryToSell(backtestClosingPrices[-1:].values[0])
        
    def tryToBuy(self,backtestClosingPrice):
        if self.strategy.shouldItBuy(self.indicators) == True and self.strategy.hasAlreadyBought == False:
            #print("####BUY####",self.strategy.RSI)
            self.cryptoAvailable = self.dolarsAvailable / backtestClosingPrice
            self.dolarsAvailable = 0
            self.strategy.hasAlreadyBought = True

    def tryToSell(self,backtestClosingPrice):
        if self.strategy.shouldItSell(self.indicators) == True and self.strategy.hasAlreadyBought == True:
            #print("####SELL####",self.strategy.RSI)
            self.dolarsAvailable = backtestClosingPrice * self.cryptoAvailable
            self.cryptoAvailable = 0
            self.strategy.hasAlreadyBought = False   
     
    def resetCurrency(self):
        self.dolarsAvailable = 100
        self.cryptoAvailable = 0
        self.wealthInDolars = 0
        self.strategy.hasAlreadyBought = False
        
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