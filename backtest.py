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
        self.lastCandle = None
        self.timeInterval = ""
        self.coinSymbol = ""
        self.candlesUntilWeCanTrade = 200
        self.warmUpDataLength = 5
        self.exposition = 0
        self.wallet = {"dolars": self.inputInformation.initialDolars, "crypto": 0}
        self.allHistoricalCandles = pd.DataFrame()
        self.tradeInformation = {}
        self.tradesRepository = []
    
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
        self.strategyInstructions = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)
        #print(self.strategy)
        print(self.strategy.getMarketTendency())
        if self.strategyInstructions["trade"] == False:
            return
        print(self.strategyInstructions)
        #print(self.indicators)
        if self.strategyInstructions["operation"] == "Buy":
            self.buy()

        elif self.strategyInstructions["operation"] == "Sell":
            self.sell()
        
    def buy(self):
        self.saveWalletBeforeExchange()

        self.tradeInformation["DollarsBeforeBuy"]  = self.wallet["dolars"]
        self.tradeInformation["CrytoBeforeBuy"]  = self.wallet["crypto"]

        self.wallet["dolars"] -= self.strategyInstructions["dolarsToSell"]
        self.wallet["crypto"] += (self.strategyInstructions["dolarsToSell"] / self.currentPrice)*(1-self.inputInformation.fee) 

        self.tradeInformation["CryptoAfterBuy"] = self.wallet["crypto"]
        self.tradeInformation["DolarsAfterBuy"] = self.wallet["dolars"]

        dateOfBuy = self.lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        #print(dateFormatted)
        self.tradeInformation["BuyDate"] = dateFormatted
        self.tradeInformation["BuyPrice"] = self.currentPrice

        self.manageAfterExchange()

    def saveWalletBeforeExchange(self):
        if self.strategy.isTradeOpen:
            self.tradeInformation["CryptoBeforeOpen"] = self.wallet["crypto"]
            self.tradeInformation["DolarsBeforeOpen"] = self.wallet["dolars"]
        else:
            self.tradeInformation["CryptoBeforeClose"] = self.wallet["crypto"]
            self.tradeInformation["DolarsBeforeClose"] = self.wallet["dolars"]
            
    def manageAfterExchange(self):
        if self.strategy.isTradeOpen:
            self.openTrade()
        else:
            self.closeTrade()

    def openTrade(self):
        self.exposition = 0
        self.tradeInformation["CryptoAfterOpen"] = self.wallet["crypto"]
        self.tradeInformation["DolarsAfterOpen"] = self.wallet["dolars"]
    
    def closeTrade(self):
        self.tradeInformation["CryptoAfterClose"] = self.wallet["crypto"]
        self.tradeInformation["DolarsAfterClose"] = self.wallet["dolars"]

        self.saveTradeMetrics()
        self.saveTradeInformations()
        self.checkIfBadTradingLimitMet()

    def saveTradeMetrics(self):
        self.tradeInformation["Exposition"] = self.exposition
        self.tradeInformation["DolarsObtained"] = self.tradeInformation["DolarsAfterClose"] - self.tradeInformation["DolarsBeforeOpen"]
        self.tradeInformation["CryptoObtained"] = self.tradeInformation["CryptoAfterClose"] - self.tradeInformation["CryptoBeforeOpen"]
        self.updatePercentageProfits()
        self.tradeInformation["Winner"] = self.calculateWinner(self.tradeInformation["DolarsObtained"] + self.tradeInformation["CryptoObtained"])

    def updatePercentageProfits(self):
        self.tradeInformation["CryptoObtained_%"] = 0
        self.tradeInformation["DolarsObtained_%"] = 0
        if self.tradeInformation["DolarsBeforeOpen"] != 0:
            self.tradeInformation["DolarsObtained_%"] = self.tradeInformation["DolarsObtained"] / self.tradeInformation["DolarsBeforeOpen"]
        if self.tradeInformation["CryptoBeforeOpen"] != 0:
            self.tradeInformation["CryptoObtained_%"] = self.tradeInformation["CryptoObtained"] / self.tradeInformation["CryptoBeforeOpen"]
    
    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0
    
    def saveTradeInformations(self):
        self.tradeInformation["Strategy"] = self.strategy.codeName
        self.tradeInformation["TimeInterval"] = self.timeInterval
        self.tradeInformation["CryptoTraded"] = self.coinSymbol
        self.tradesRepository.append(self.tradeInformation)
        #print(self.tradeInformation)
        print("   Trade Closed - NetProfits: \t{} USD \t {} Crypto  \t-  Exposition: {}".format(round(self.tradeInformation["DolarsObtained"],3),
                                                                                            round(self.tradeInformation["CryptoObtained"],3),
                                                                                            self.tradeInformation["Exposition"]))
        self.tradeInformation = {}

    def checkIfBadTradingLimitMet(self):
        if self.wallet["dolars"] < self.inputInformation.minDollarsToTradeInBinance:
            print('Horrible results. Aborting trades.')
            self.withdraw = True

    def sell(self):
        self.saveWalletBeforeExchange()
        
        self.tradeInformation["DollarsBeforeSell"]  = self.wallet["dolars"]
        self.tradeInformation["CrytoBeforeSell"]  = self.wallet["crypto"]

        self.wallet["crypto"] -= self.strategyInstructions["cryptoToSell"]
        self.wallet["dolars"] += self.strategyInstructions["cryptoToSell"] * self.currentPrice * (1-self.inputInformation.fee)

        self.tradeInformation["CryptoAfterSell"] = self.wallet["crypto"]
        self.tradeInformation["DolarsAfterSell"] = self.wallet["dolars"]

        dateOfSell = self.lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfSell))
        print(dateFormatted)
        self.tradeInformation["SellDate"] = dateFormatted
        self.tradeInformation["SellPrice"] = self.currentPrice

        self.manageAfterExchange()

    def resetEnvironment(self): 
        self.exposition = 0
        self.wallet = {"dolars": self.inputInformation.initialDolars, "crypto": 0}
        self.strategy.resetEnvirment()
        self.tradeInformation = {}
    
    def generateCSV(self):
        backtestResults = pd.DataFrame(self.tradesRepository)   
        backtestResults.to_csv("backtestResults.csv", sep=';',decimal=',', index = False)

backtest = Backtest()
backtest.execute()
