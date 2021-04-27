from MomentumStategy import MomentumStategy
from EMAStrategy import TendencyEMAStategy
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
        self.marketData=MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.backtestClosingPrices = pd.DataFrame()
        self.backtestLowestPrices = pd.DataFrame()
        self.strategy = None
        self.timeInterval = ""
        self.coinSymbol = ""
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.dollarsExpended = 0
        self.cryptoAvailable = 0
        self.backtestClosingPrices = pd.DataFrame()
        self.dailyPrices = pd.DataFrame()
        self.dailyLowestPrices = pd.DataFrame()
        self.minutePrices = pd.DataFrame()
        self.withdraw = False
        self.transactionPairDataFrame = pd.DataFrame(columns=['BuyDate','BuyPrice','SellDate','SellPrice','DollarsObtained','CryptoSold','Exposition','TransactionProfit','Winner','StrategyUsed','TimeIntervalinMinutes','CryptoUsed'])
        self.rowOfTransactionPair = []
    
    def generateCSV(self):
        backtestResults = self.executeHistoricalBacktestForDifferentStrategy()
        backtestResults.to_csv("backtestResults.csv")

    def executeHistoricalBacktestForDifferentStrategy(self):
        for strategy in self.inputInformation.listOfStrategies:
            self.strategy = strategy
            self.executeHistoricalBacktestForDifferentCrypto()

        return self.transactionPairDataFrame

    def executeHistoricalBacktestForDifferentCrypto(self):
        for crypto in self.inputInformation.cryptoList:
            self.coinSymbol = crypto
            self.executeHistoricalBacktestForDifferentTimeInterval()

    def executeHistoricalBacktestForDifferentTimeInterval(self):
        for timeInterval in self.inputInformation.backtestTimeIntervalList:
            self.timeInterval = timeInterval
            self.executeHistoricalBacktest()
            self.resetEnvironment()

    def resetEnvironment(self):
        self.cryptoAvailable = 0
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.strategy.hasAlreadyBought = False
        self.rowOfTransactionPair = []    

    def executeHistoricalBacktest(self):
        self.backtestClosingPrices, self.backtestLowestPrices =self.marketData.getPricesBetweenDates(self.coinSymbol.upper(),self.timeInterval)
        print("\nExecuting historical backtest on {} for a candle frequency of {}".format(self.coinSymbol,self.timeInterval))
        deltaDates=dateparser.parse(self.inputInformation.finalDate)-dateparser.parse(self.inputInformation.initialDate)
        candlesinOneDay = self.calculateNumberOfCandlesPerDay()
        
        for day in range(deltaDates.days):
            print("Un nuevo dia: ", day)
            self.dailyPrices = self.backtestClosingPrices[candlesinOneDay*day:candlesinOneDay*(day+1)]
            self.dailyLowestPrices = self.backtestLowestPrices[candlesinOneDay*day:candlesinOneDay*(day+1)]
            self.executeSingleBacktest()
        #    print("\tDay {} - Profits = {} % ".format(day+1, profit))
            
            if self.withdraw == True:
                self.withdraw = False
                break  

    def calculateNumberOfCandlesPerDay(self):
        minuteinOneDay=1440
        timeIntervalInteger=int(re.search(r'\d+', self.timeInterval).group())
        return int(minuteinOneDay/timeIntervalInteger)

    def executeSingleBacktest(self):
        for backtestCandle in enumerate(self.dailyPrices[self.indicators.RSIPeriodsConsidered:]):
            iteration = backtestCandle[0]
            initialCandle = iteration
            finalCandle = self.indicators.RSIPeriodsConsidered + iteration
            self.minutePrices = self.dailyPrices[initialCandle:finalCandle]
            self.executeStrategy()

            if self.withdraw == True:
                break
            
    def executeStrategy(self):
        self.indicators.updateAllIndicatores(self.minutePrices,self.backtestLowestPrices)
        #print("-- Price = {} - RSI = {}".format(self.minutePrices[-1:].values[0],self.indicators.RSI))
        self.tryToBuy()
        self.tryToSell()
    
    def tryToApplyStopLoss(self):
        backtestClosingPrice = self.minutePrices[-1:]
        if self.strategy.isPriceUnderStopLoss(backtestClosingPrice, self.indicators):
            self.dolarsAvailable = backtestClosingPrice * self.cryptoAvailable * (1-self.inputInformation.fee) 
            self.cryptoAvailable = 0
            self.strategy.hasAlreadyBought = False
        
    def tryToBuy(self):
        backtestClosingPrice = self.minutePrices[-1:]
        if self.strategy.shouldItBuy(self.indicators) == True :
            #print("####BUY####",self.strategy.RSI)
            self.dollarsExpended = self.dolarsAvailable
            self.cryptoAvailable = (self.dolarsAvailable / backtestClosingPrice.values[0])*(1-self.inputInformation.fee)            
            self.dolarsAvailable = 0
            self.strategy.hasAlreadyBought = True
            
            dateofBuy=backtestClosingPrice.index.values[0]
            infoCollectedList = [dateofBuy,backtestClosingPrice.values[0]]
            self.collectRowOfTransactionPair(infoCollectedList)
    
    def tryToSell(self):
        backtestClosingPrice = self.minutePrices[-1:]
        if self.strategy.shouldItSell(self.indicators) == True:
            #print("####SELL####",self.strategy.RSI)
            cryptoWealthInDollars = backtestClosingPrice.values[0] * self.cryptoAvailable
            self.dolarsAvailable = cryptoWealthInDollars*(1-self.inputInformation.fee)
            self.strategy.hasAlreadyBought = False

            dateofSell = backtestClosingPrice.index.values[0]
            dollarsAvailable = self.dolarsAvailable
            cryptoAvailable = self.cryptoAvailable
            infoCollectedList = [dateofSell,backtestClosingPrice.values[0],dollarsAvailable,cryptoAvailable]
            self.collectRowOfTransactionPair(infoCollectedList)

            self.cryptoAvailable = 0
            
            exposition = self.calculateExposition()
            profitWithFee =self.calculateNetProfit(withFee=True)
            isWinnerWithFee = self.calculateWinner(profitWithFee)
            strategyUsed = self.strategy.codeName
            timeInterval = self.timeInterval
            cryptoUsed = self.coinSymbol
            infoCollectedList = [exposition,profitWithFee,isWinnerWithFee,strategyUsed,timeInterval,cryptoUsed]
            self.collectRowOfTransactionPair(infoCollectedList)
            
            newIndex=len(self.transactionPairDataFrame)
            self.transactionPairDataFrame.loc[newIndex]=self.rowOfTransactionPair
            self.rowOfTransactionPair = []
            minDollarsToTrade = 10
            if self.dolarsAvailable < minDollarsToTrade:
                print('ALF se quedo pato !!!')
                self.withdraw = True
            

    def calculateNetProfit(self,withFee):
        buycost = self.rowOfTransactionPair[1]
        sellcost = self.rowOfTransactionPair[3]
        if withFee == False:
            return (sellcost-buycost)/buycost
        else:
            return (self.dolarsAvailable-self.dollarsExpended)/self.dollarsExpended


    def calculateExposition(self):
        buyDate = self.rowOfTransactionPair[0]
        sellDate = self.rowOfTransactionPair[2]
        timeofExposition = sellDate - buyDate
        timeIntervalInteger = int(re.search(r'\d+', self.timeInterval).group())
        numberOfCandlesInExposition=(timeofExposition.astype('timedelta64[m]')/timeIntervalInteger).astype('int')
        
        return numberOfCandlesInExposition

    def calculateWinner(self,profit):
        if profit !=0:
            return (profit/abs(profit)).clip(min=0)
        else:
            return 0

    def collectRowOfTransactionPair(self,collectedInfo):
            for info in collectedInfo:
                self.rowOfTransactionPair.append(info)


backtest = Backtest()
backtest.generateCSV()