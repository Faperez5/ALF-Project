from MomentumStategy import MomentumStategy
from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import math
import random
import json
import dateparser
import re
class Backtest:
    
    def __init__(self):
        self.inputInformation = InputInformation()
        self.initialWealth = self.inputInformation.dolarsAvailable 
        self.marketData=MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.backtestClosingPrices = pd.DataFrame()
        self.strategy = None
        self.cryptoAvailable = 0
        self.cryptoWealthInDolars = 0
        self.WealthInDolars = self.initialWealth
        self.dailyPrices = pd.DataFrame()
        self.OperationsData = pd.DataFrame(columns=['BuyDate','BuyPrice','SellDate','SellPrice','Exposition','OperationProfit','OperationProfitWithFee','WinnerWithoutFee','WinnerWithFee','StrategyUsed','TimeIntervalinMinutes'])
        self.RowofOperationData = []
        

    def executeHistoricalBacktestForDifferentStrategy(self):

        for strategy in self.inputInformation.listOfStrategys:
            self.strategy = strategy
            self.executeHistoricalBacktestForDifferentCrypto()
            self.resetEnvironment()
        
        return self.OperationsData


    def executeHistoricalBacktestForDifferentCrypto(self):
        for crypto in self.inputInformation.cryptoList:
            self.inputInformation.coinSymbol = crypto
            self.executeHistoricalBacktest()
            self.resetEnvironment()

    
    def executeHistoricalBacktest(self):
        crypto = self.inputInformation.coinSymbol
        self.backtestClosingPrices=self.marketData.getClosingPricesBetweenDates(crypto.upper())
        print("\nExecuting historical backtest on {}".format(crypto))
        deltaDates=dateparser.parse(self.inputInformation.finalDate)-dateparser.parse(self.inputInformation.initialDate)
        minuteinOneDay=1440
        for day in range(deltaDates.days):

            self.dailyPrices = self.backtestClosingPrices[minuteinOneDay*day:minuteinOneDay*(day+1)]
            self.executeSingleBacktest()
        #    profit = round(self.currentWealthInDolars-100,2)
        #    print("\tDay {} - Profits = {} % ".format(day+1, profit))
            if self.WealthInDolars + self.cryptoWealthInDolars <10:
                print('ALF se quedo pato')
                break            
    

    def calculateNetProfit(self,buycost,sellcost):

        return (sellcost-buycost)/buycost


    def calculateExposition(self,BuyDate,SellDate):
        timeofExposition = SellDate - BuyDate
        timeIntervalInteger = int(re.search(r'\d+', self.inputInformation.timeInterval).group())
        NumberOfCandlesInExposition=timeofExposition.astype('timedelta64[m]')/timeIntervalInteger
        
        return NumberOfCandlesInExposition

    def calculateWinner(self,profit):
        if profit !=0:
            return (profit/abs(profit)).clip(min=0)
        else:
            return 0

    def executeSingleBacktest(self):
        for iteration,backtestClosingPrice in enumerate(self.dailyPrices[self.indicators.RSIPeriodsConsidered:]):
            initial_min = iteration
            final_min = self.indicators.RSIPeriodsConsidered + iteration
            self.minutePrices = self.dailyPrices[initial_min:final_min]
            self.executeStrategy(self.minutePrices)
            

    def executeStrategy(self,backtestClosingPrices):
        self.indicators.updateRSI(backtestClosingPrices)
        #print("-- Price = {} - RSI = {}".format(closingPrices[-1:].values[0],self.strategy.RSI))
        self.tryToBuy(backtestClosingPrices[-1:])
        self.tryToSell(backtestClosingPrices[-1:])
        

        
    def tryToBuy(self,backtestClosingPrice):
        if self.strategy.shouldItBuy(self.indicators) == True and self.strategy.hasAlreadyBought == False:
            #print("####BUY####",self.strategy.RSI)
            self.cryptoAvailable = self.inputInformation.dolarsAvailable / backtestClosingPrice.values[0]
            self.inputInformation.dolarsAvailable = 0
            self.strategy.hasAlreadyBought = True
            self.cryptoWealthInDolars = (self.cryptoAvailable*(1-self.inputInformation.fee))*backtestClosingPrice.values[0]
            DateofBuy=backtestClosingPrice.index.values[0]
            self.RowofOperationData.append(DateofBuy)
            self.RowofOperationData.append(backtestClosingPrice.values[0])

            
    def tryToSell(self,backtestClosingPrice):
        if self.strategy.shouldItSell(self.indicators) == True and self.strategy.hasAlreadyBought == True:
            #print("####SELL####",self.strategy.RSI)
            self.inputInformation.dolarsAvailable = backtestClosingPrice.values[0] * self.cryptoAvailable
            self.cryptoAvailable = 0
            self.strategy.hasAlreadyBought = False

            self.WealthInDolars = self.inputInformation.dolarsAvailable*(1-self.inputInformation.fee)
            ProfitWithFee = self.calculateNetProfit(self.cryptoWealthInDolars,self.WealthInDolars)
            DateofSell = backtestClosingPrice.index.values[0]
            
            self.RowofOperationData.append(DateofSell)
            self.RowofOperationData.append(backtestClosingPrice.values[0])
            Profit = self.calculateNetProfit(self.RowofOperationData[1], self.RowofOperationData[3])
            ProfitWithFee =self.calculateNetProfit(self.cryptoWealthInDolars,self.WealthInDolars)
            Exposition = self.calculateExposition(self.RowofOperationData[0],self.RowofOperationData[2])
            IsWinnerWithoutFee = self.calculateWinner(Profit)
            IsWinnerWithFee = self.calculateWinner(ProfitWithFee)
            self.RowofOperationData.append(Exposition)
            self.RowofOperationData.append(Profit)
            self.RowofOperationData.append(ProfitWithFee)
            self.RowofOperationData.append(IsWinnerWithoutFee)
            self.RowofOperationData.append(IsWinnerWithFee)
            self.RowofOperationData.append(self.strategy.codeName)
            self.RowofOperationData.append(self.inputInformation.timeInterval)
            newIndex=len(self.OperationsData)
            self.OperationsData.loc[newIndex]=self.RowofOperationData
            self.RowofOperationData = []
    def resetEnvironment(self):
        self.cryptoAvailable = 0
        self.cryptoWealthInDolars = 0
        self.WealthInDolars = self.initialWealth
        self.strategy.hasAlreadyBought = False
        self.RowofOperationData = []

backtest = Backtest()
backtestResults =backtest.executeHistoricalBacktestForDifferentStrategy()
backtestResults.to_csv("backtestResults.csv")
