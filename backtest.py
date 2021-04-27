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
        self.currenPrice = None
        self.withdraw = False
        self.timeInterval = ""
        self.coinSymbol = ""
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.candlesUntilWeCanTrade = 25
        self.exposition = 0
        self.dollarsExpended = 0
        self.cryptoAvailable = 0
        self.allHistoricalCandles = pd.DataFrame()
        self.closePrices = pd.DataFrame()
        self.lowestPrices = pd.DataFrame()
        self.transactionPairDataFrame = pd.DataFrame(columns=['BuyDate','BuyPrice','SellDate','SellPrice',
                                                            'DollarsObtained','CryptoSold','Exposition',
                                                            'ProfitInDolars','Winner','StrategyUsed',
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
        candleCount = 0
        for date , newCandle in self.allHistoricalCandles.iterrows():
            candleCount += 1
            if candleCount < self.candlesUntilWeCanTrade:
                continue
            revealedCandlesSoFar = self.allHistoricalCandles[:candleCount]
            self.closePrices = revealedCandlesSoFar['close'].astype('float')
            self.lowestPrices = revealedCandlesSoFar['low'].astype('float')
            self.currentCandle = newCandle
            self.executeStrategy()
            if self.withdraw == True:
                break  

    def executeStrategy(self):
        self.exposition += 1
        self.currenPrice = float(self.currentCandle['close'])
        self.indicators.updateAllIndicatores(self.closePrices, self.lowestPrices)
        if self.strategy.isPriceUnderStopLoss(self.currenPrice, self.indicators):
            self.applyStopLoss()
            return
        if self.strategy.shouldItBuy(self.indicators):
            self.buy()
            return
        if self.strategy.shouldItSell(self.indicators):
            self.sell()
        
    
    def applyStopLoss(self):
        self.sell()
        
    def buy(self):
        self.dollarsExpended = self.dolarsAvailable
        self.cryptoAvailable = (self.dolarsAvailable / self.currenPrice)*(1-self.inputInformation.fee)            
        self.dolarsAvailable = 0
        self.strategy.hasAlreadyBought = True
        self.exposition = 0
        
        dateOfBuy = self.currentCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        infoCollectedList = [dateFormatted,self.currenPrice]
        self.collectRowOfTransactionPair(infoCollectedList)
    
    def sell(self):
        self.dolarsAvailable = self.currenPrice * self.cryptoAvailable * (1-self.inputInformation.fee)
        dateOfSell = self.currentCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfSell))
        infoCollectedList = [dateFormatted, self.currenPrice, self.dolarsAvailable, self.cryptoAvailable]
        self.collectRowOfTransactionPair(infoCollectedList)
        self.cryptoAvailable = 0
        self.strategy.hasAlreadyBought = False
        self.addNewTransactionPair()
        self.checkIfBadTradingLimitMet()
        
    def addNewTransactionPair(self):
        exposition = self.exposition
        profitWithFee =self.calculateNetProfit(withFee=True)
        isWinnerWithFee = self.calculateWinner(profitWithFee)
        strategyUsed = self.strategy.codeName
        timeInterval = self.timeInterval
        cryptoUsed = self.coinSymbol
        infoCollectedList = [exposition,profitWithFee,isWinnerWithFee,strategyUsed,timeInterval,cryptoUsed]
        self.collectRowOfTransactionPair(infoCollectedList)
        
        newIndex=len(self.transactionPairDataFrame)
        self.transactionPairDataFrame.loc[newIndex] = self.rowOfTransactionPair
        print("\tTrade Closed. Profits: {} USD , Exposition: {}".format(round(profitWithFee,3),exposition))
        self.rowOfTransactionPair = []
        
    
    def checkIfBadTradingLimitMet(self):
        if self.dolarsAvailable < self.strategy.minDollarsToTrade:
            print('Horrible results. Aborting trades.')
            self.withdraw = True

    def calculateNetProfit(self,withFee):
        return self.dolarsAvailable-self.dollarsExpended

    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0

    def collectRowOfTransactionPair(self,collectedInfo):
        for info in collectedInfo:
            self.rowOfTransactionPair.append(info)
    
    def resetEnvironment(self):  #Revisar correcto reseteo
        self.cryptoAvailable = 0
        self.exposition = 0
        self.dolarsAvailable = self.inputInformation.dolarsAvailable
        self.strategy.hasAlreadyBought = False
        self.rowOfTransactionPair = []
    
    def generateCSV(self):
        backtestResults = self.transactionPairDataFrame
        backtestResults.to_csv("backtestResults.csv", sep=';',decimal=',')


backtest = Backtest()
backtest.execute()
