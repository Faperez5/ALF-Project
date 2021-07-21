from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators
from OutputCoordinator import OutputCoordinator

from datetime import timedelta   
import pandas as pd
import dateparser
import time

class Backtest:
    
    def __init__(self): 
        self.inputInformation = InputInformation() 
        self.marketData=MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.outputCoordinator = OutputCoordinator()
        self.strategy = None
        self.currentPrice = None
        self.withdraw = False
        self.lastCandle = None
        self.timeInterval = ""
        self.coinSymbol = ""
        self.candlesUntilWeCanTrade = 200
        self.warmUpDataLength = 5
        self.exposition = 0
        self.wallet = {"dolars": self.inputInformation.initialDolars, "crypto": 0}
        self.allHistoricalCandles = pd.DataFrame()

    def execute(self):
        print("Executing backtest ...")
        self.executeBacktestForDifferentCrypto()
        self.exportResults()
        print("... backtest done!")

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
            warmUpTime = timedelta(minutes = nominalTime * convertionToMinutes * self.candlesUntilWeCanTrade * self.warmUpDataLength)
            dateTime1 = dateparser.parse(self.inputInformation.initialDate) - warmUpTime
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
            self.outputCoordinator.intializeStrategySummary( strategy, self.wallet, self.coinSymbol, self.timeInterval )
            self.executeHistoricalBacktest()
            self.outputCoordinator.accountStrategyTrades(strategy, self.timeInterval, self.coinSymbol, self.currentPrice, self.wallet)
            self.resetEnvironment()

    def executeHistoricalBacktest(self):
        print("Strategy: {} | Coin: {} |  Time interval: {}".format(self.strategy.codeName, self.coinSymbol,self.timeInterval)) 
        for candleCount , (date, newCandle) in enumerate(self.allHistoricalCandles.iterrows()):
            if candleCount <  self.warmUpDataLength * self.candlesUntilWeCanTrade:
                self.lastCandle = newCandle
                continue
            self.outputCoordinator.setInitialStrategyPrice(newCandle)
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
        self.strategyInstructions = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)
        if self.strategyInstructions["trade"] == False:
            return
        print("\tOperation: {}\t Dolars to sell: {}\tCrypto to sell: {}".format(self.strategyInstructions["operation"],
                                                                                round(self.strategyInstructions["dolarsToSell"],1),
                                                                                round(self.strategyInstructions["cryptoToSell"],3)))
        
        if self.strategyInstructions["operation"] == "Buy":
            self.buy()

        elif self.strategyInstructions["operation"] == "Sell":
            self.sell()
        
    def buy(self):
        self.outputCoordinator.manageBeforeExchange(self.wallet, self.lastCandle, self.currentPrice, self.strategyInstructions)
        self.wallet["dolars"] -= self.strategyInstructions["dolarsToSell"]
        self.wallet["crypto"] += (self.strategyInstructions["dolarsToSell"] / self.currentPrice)*(1-self.inputInformation.fee) 
        self.outputCoordinator.manageAfterExchange(self.wallet, self.indicators, self.strategy, self.exposition)
        self.exposition = 0

    def sell(self):
        self.outputCoordinator.manageBeforeExchange(self.wallet, self.lastCandle, self.currentPrice, self.strategyInstructions)
        self.wallet["crypto"] -= self.strategyInstructions["cryptoToSell"]
        self.wallet["dolars"] += self.strategyInstructions["cryptoToSell"] * self.currentPrice * (1-self.inputInformation.fee)
        self.outputCoordinator.manageAfterExchange(self.wallet, self.indicators, self.strategy, self.exposition)
        self.exposition = 0
        self.checkIfBadTradingLimitMet()

    def checkIfBadTradingLimitMet(self):
        if self.wallet["dolars"] < self.inputInformation.minDollarsToTradeInBinance:
            print('Horrible results. Aborting trades.')
            self.withdraw = True

    def resetEnvironment(self): 
        self.exposition = 0
        self.wallet = {"dolars": self.inputInformation.initialDolars, "crypto": 0}
        self.strategy.resetEnvironment()
        self.outputCoordinator.reset()
    
    def exportResults(self):
        self.outputCoordinator.setFee(self.inputInformation.fee)
        self.outputCoordinator.exportResultsToExcel()

initialTimeinSeconds = time.time()

backtest = Backtest()
backtest.execute()

finalTimeinSeconds = time.time()
secondsElapsed = round(finalTimeinSeconds - initialTimeinSeconds, 2)
print("Time elapsed: {} seconds ".format(secondsElapsed))
