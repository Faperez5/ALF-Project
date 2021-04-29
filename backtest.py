from MomentumStategy import MomentumStategy
from EMAStrategy import TendencyEMAStategy
from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators
import pandas as pd
import dateparser
import re

class Backtest:
    
    def __init__(self): 
        self.inputInformation = InputInformation() 
        self.marketData=MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.strategy = None
        self.currentPrice = None
        self.withdraw = False
        self.timeInterval = ""
        self.coinSymbol = ""
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.candlesUntilWeCanTrade = 25
        self.exposition = 0
        self.stopLossActivation = 0
        self.dollarsExpended = 0
        self.cryptoAvailable = 0
        self.allHistoricalCandles = pd.DataFrame()
        self.transactionPairDataFrame = pd.DataFrame(columns=['BuyDate','BuyPrice','SellDate','SellPrice',
                                                            'DollarsObtained','CryptoSold','Exposition',
                                                            'Profit','Winner','StopLossActivation','StrategyUsed',
                                                            'TimeIntervalinMinutes','CryptoUsed'])
        self.rowOfTransactionPair = []
    
    def execute(self):
        print("Executing backtest ...")
        self.executeBacktestForDifferentCrypto()
        self.generateCSV()

    def executeBacktestForDifferentCrypto(self):
        for crypto in self.inputInformation.cryptoList:
            self.coinSymbol = crypto
            self.executeBacktestForDifferentTimeInterval()

    def executeBacktestForDifferentTimeInterval(self):
        for timeInterval in self.inputInformation.backtestTimeIntervalList:
            self.timeInterval = timeInterval
            self.allHistoricalCandles = self.marketData.getCandlesBetweenDates(self.coinSymbol.upper(),self.timeInterval)
            self.executeBacktestForDifferentStrategy()
    
    def executeBacktestForDifferentStrategy(self):
        for strategy in self.inputInformation.listOfStrategies:
            self.strategy = strategy
            self.executeHistoricalBacktest()
            self.resetEnvironment()

    def executeHistoricalBacktest(self):
        print("Strategy: {} | Coin: {} |  Time interval: {}".format(self.strategy.codeName, self.coinSymbol,self.timeInterval)) 
        for candleCount , (date, newCandle) in enumerate(self.allHistoricalCandles.iterrows()):
            if candleCount < self.candlesUntilWeCanTrade:
                continue
            revealedCandlesSoFar = self.allHistoricalCandles[:candleCount]
            closePrices = revealedCandlesSoFar['close'][-self.candlesUntilWeCanTrade:].astype('float')
            lowestPrices = revealedCandlesSoFar['low'][-self.candlesUntilWeCanTrade:].astype('float')
            highestPrices = revealedCandlesSoFar['high'][-self.candlesUntilWeCanTrade:].astype('float')
            self.indicators.updateAllIndicators(closePrices, lowestPrices , highestPrices)
            self.currentCandle = newCandle
            self.executeStrategy()
            if self.withdraw == True:
                break  

    def executeStrategy(self):
        self.exposition += 1
        self.currentPrice = float(self.currentCandle['close'])
        if self.strategy.isPriceUnderStopLoss(self.currentPrice, self.indicators):
            self.applyStopLoss()
            return
        if self.strategy.shouldItBuy(self.indicators):
            self.buy()
            return
        if self.strategy.shouldItSell(self.indicators):
            self.sell()
    
    def applyStopLoss(self):
        if self.strategy.hasAlreadyBought == True:
            self.stopLossActivation = 1
            self.sell()
        
    def buy(self):
        self.dollarsExpended = self.dolarsAvailable
        self.cryptoAvailable = (self.dolarsAvailable / self.currentPrice)*(1-self.inputInformation.fee)            
        self.dolarsAvailable = 0
        self.strategy.hasAlreadyBought = True
        self.exposition = 0
        self.stopLossActivation = 0
        dateOfBuy = self.currentCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        infoCollectedList = [dateFormatted,self.currentPrice]
        self.collectRowOfTransactionPair(infoCollectedList)
    
    def sell(self):
        self.dolarsAvailable = self.currentPrice * self.cryptoAvailable * (1-self.inputInformation.fee)
        dateOfSell = self.currentCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfSell))
        infoCollectedList = [dateFormatted, self.currentPrice, self.dolarsAvailable, self.cryptoAvailable]
        self.collectRowOfTransactionPair(infoCollectedList)
        self.cryptoAvailable = 0
        self.strategy.hasAlreadyBought = False
        self.addNewTransactionPair()
        self.checkIfBadTradingLimitMet()
        
    def addNewTransactionPair(self):
        exposition = self.exposition
        profitWithFee =self.calculateProfit()
        isWinnerWithFee = self.calculateWinner(profitWithFee)
        isStopLossActivated = self.stopLossActivation
        strategyUsed = self.strategy.codeName
        timeInterval = self.timeInterval
        cryptoUsed = self.coinSymbol
        infoCollectedList = [exposition,profitWithFee,isWinnerWithFee,isStopLossActivated,strategyUsed,timeInterval,cryptoUsed]
        self.collectRowOfTransactionPair(infoCollectedList)
        
        newIndex=len(self.transactionPairDataFrame)
        self.transactionPairDataFrame.loc[newIndex] = self.rowOfTransactionPair
        if not self.inputInformation.profitInPercentage:
            print("\tTrade Closed. Profits: {} USD , Exposition: {}".format(round(profitWithFee,3),exposition))
        else:
            print("\tTrade Closed. Profits: {} % , Exposition: {}".format(round(profitWithFee,5),exposition))
  
        self.rowOfTransactionPair = []
        self.noMoneytoTradeExceptionHandler()
    
    def checkIfBadTradingLimitMet(self):
        if not self.inputInformation.infiniteTrades:
            if self.dolarsAvailable < self.inputInformation.minDollarsToTradeInBinance:
                print('Horrible results. Aborting trades.')
                self.withdraw = True
        else:
            pass

    def calculateProfit(self):
        if not self.inputInformation.profitInPercentage:
            return self.dolarsAvailable-self.dollarsExpended
        else:
            return (self.dolarsAvailable-self.dollarsExpended)/self.dollarsExpended

    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0

    def collectRowOfTransactionPair(self,collectedInfo):
        for info in collectedInfo:
            self.rowOfTransactionPair.append(info)
    
    def noMoneytoTradeExceptionHandler(self):
        if self.dolarsAvailable == 0:
            self.dolarsAvailable = self.inputInformation.dolarsAvailable
    
    def resetEnvironment(self): 
        self.cryptoAvailable = 0
        self.exposition = 0
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.strategy.hasAlreadyBought = False
        self.rowOfTransactionPair = []
    
    def generateCSV(self):
        backtestResults = self.transactionPairDataFrame
        backtestResults.to_csv("backtestResults.csv", sep=';',decimal=',', index = False)

backtest = Backtest()
backtest.execute()
