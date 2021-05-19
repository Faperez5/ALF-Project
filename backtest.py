from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators

from datetime import timedelta   
import pandas as pd
import dateparser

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
        self.candlesUntilWeCanTrade = 20
        self.warmUpDataLength = 5
        self.exposition = 0
        self.stopLossActivation = False
        self.dollarsExpended = 0
        self.cryptoAvailable = 0
        self.wallet = {'dolars': self.inputInformation.initialDolars, "crypto": 0}
        self.allHistoricalCandles = pd.DataFrame()
        self.transactionPairDataFrame = pd.DataFrame(columns=['BuyDate','BuyPrice','SellDate','SellPrice',
                                                            'DollarsObtained','CryptoSold','Exposition',
                                                            'NetProfit','PercentageProfit','Winner','StopLossActivation','StrategyUsed',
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
            unitTime = self.timeInterval[-1]
            nominalTime = int(self.timeInterval[:-1])
            convertionToMinutes = self.getConvertionUnitInMinutes(unitTime)
            dateTime1 = dateparser.parse(self.inputInformation.initialDate) - timedelta(minutes=nominalTime * convertionToMinutes * self.candlesUntilWeCanTrade * self.warmUpDataLength)
            dateTime2 = dateparser.parse(self.inputInformation.finalDate)
            self.allHistoricalCandles = self.marketData.getCandlesBetweenDates(self.coinSymbol.upper(),self.timeInterval, dateTime1, dateTime2)
            self.executeBacktestForDifferentStrategy()
    
    def getConvertionUnitInMinutes(self, unitTime):
        convertionToMinutes = None
        if unitTime == "m":
            convertionToMinutes = 1
        if unitTime == "h":
            convertionToMinutes = 60
        if unitTime == "d":
            convertionToMinutes = 60 * 24
        return convertionToMinutes
    
    def executeBacktestForDifferentStrategy(self):
        for strategy in self.inputInformation.listOfStrategies:
            self.strategy = strategy
            self.executeHistoricalBacktest()
            self.resetEnvironment()

    def executeHistoricalBacktest(self):
        print("Strategy: {} | Coin: {} |  Time interval: {}".format(self.strategy.codeName, self.coinSymbol,self.timeInterval)) 
        for candleCount , (date, newCandle) in enumerate(self.allHistoricalCandles.iterrows()):
            if candleCount <  self.warmUpDataLength * self.candlesUntilWeCanTrade:
                self.lastCandle = newCandle
                continue
            revealedCandlesSoFar = self.allHistoricalCandles[:candleCount]
            closePrices = revealedCandlesSoFar['close'].astype('float')
            lowestPrices = revealedCandlesSoFar['low'].astype('float')
            highestPrices = revealedCandlesSoFar['high'].astype('float')
            self.indicators.updateAllIndicators(closePrices, lowestPrices , highestPrices)
            self.currentCandle = newCandle
            self.executeStrategy()
            self.lastCandle = newCandle
            if self.withdraw == True:
                break 
            
    def executeStrategy(self):
        self.exposition += 1
        self.currentPrice = float(self.currentCandle['open'])
        response = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)

        if response["trade"] == False:
            return

        if response["operation"] == "StopLoss":
            self.applyStopLoss()
            return
        if response["operation"] == "Buy":
            self.buy()
            return
        if response["operation"] == "Sell":
            self.sell()
    



    
    def applyStopLoss(self):
        if self.strategy.hasAlreadyBought == True:
            self.stopLossActivation = True
            self.sell()
        
    def buy(self):
        self.dollarsExpended = self.dolarsAvailable
        self.cryptoAvailable = (self.dolarsAvailable / self.currentPrice)*(1-self.inputInformation.fee)            
        self.dolarsAvailable = 0
        self.strategy.hasAlreadyBought = True
        self.exposition = 0
        self.stopLossActivation = False
        dateOfBuy = self.lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        infoCollectedList = [dateFormatted,self.currentPrice]
        self.collectRowOfTransactionPair(infoCollectedList)
    
    def sell(self):
        self.dolarsAvailable = self.currentPrice * self.cryptoAvailable * (1-self.inputInformation.fee)
        dateOfSell = self.lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfSell))
        infoCollectedList = [dateFormatted, self.currentPrice, self.dolarsAvailable, self.cryptoAvailable]
        self.collectRowOfTransactionPair(infoCollectedList)
        self.cryptoAvailable = 0
        self.strategy.hasAlreadyBought = False
        self.addNewTransactionPair()
        self.checkIfBadTradingLimitMet()
        
    def addNewTransactionPair(self):
        exposition = self.exposition
        profitWithFee =self.calculateProfit(percentage = False)
        percentageProfit = self.calculateProfit(percentage = True)
        isWinnerWithFee = self.calculateWinner(profitWithFee)
        isStopLossActivated = int(self.stopLossActivation)
        strategyUsed = self.strategy.codeName
        timeInterval = self.timeInterval
        cryptoUsed = self.coinSymbol
        infoCollectedList = [exposition,profitWithFee,percentageProfit,isWinnerWithFee,isStopLossActivated,strategyUsed,timeInterval,cryptoUsed]
        self.collectRowOfTransactionPair(infoCollectedList)
        
        newIndex=len(self.transactionPairDataFrame)
        self.transactionPairDataFrame.loc[newIndex] = self.rowOfTransactionPair
        print("\tTrade Closed. NetProfits: {} USD , Percentage: {} % , Exposition: {}".format(round(profitWithFee,3),round(percentageProfit,3),exposition))
  
        self.rowOfTransactionPair = []
    
    def checkIfBadTradingLimitMet(self):
        if self.dolarsAvailable < self.inputInformation.minDollarsToTradeInBinance:
            print('Horrible results. Aborting trades.')
            self.withdraw = True

    def calculateProfit(self,percentage):
        if not percentage:
            return self.dolarsAvailable-self.dollarsExpended
        else:
            return 100 *(self.dolarsAvailable-self.dollarsExpended)/self.dollarsExpended

    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0

    def collectRowOfTransactionPair(self,collectedInfo):
        for info in collectedInfo:
            self.rowOfTransactionPair.append(info)
    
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
