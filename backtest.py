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
        self.strategySummary = {}
        self.strategySummariesRepository = []
        self.operationInformation = {}
        self.operationsRepository = []
        self.tradesRepository = []
        self.writer = pd.ExcelWriter('backtestResults.xlsx', engine='xlsxwriter')
    
    def execute(self):
        print("Executing backtest ...")
        self.executeBacktestForDifferentCrypto()
        self.exportResults()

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
            self.intializeStrategySummary()
            self.executeHistoricalBacktest()
            self.addTradesFromCurrentStrategy()
            self.resetEnvironment()

    def intializeStrategySummary(self):
        self.strategySummary["Strategy"] = self.strategy.codeName
        self.strategySummary["Coin"] = self.coinSymbol
        self.strategySummary["TimeInterval"] = self.timeInterval
        self.strategySummary["InitialPrice"] = None
        self.strategySummary["InitialDolars"] = self.wallet["dolars"]
        self.strategySummary["InitialCrypto"] = self.wallet["crypto"]

    def executeHistoricalBacktest(self):
        print("Strategy: {} | Coin: {} |  Time interval: {}".format(self.strategy.codeName, self.coinSymbol,self.timeInterval)) 
        for candleCount , (date, newCandle) in enumerate(self.allHistoricalCandles.iterrows()):
            if candleCount <  self.warmUpDataLength * self.candlesUntilWeCanTrade:
                self.lastCandle = newCandle
                continue
            if self.strategySummary["InitialPrice"] == None:
                self.strategySummary["InitialPrice"] = float(newCandle["open"])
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
        if self.strategyInstructions["trade"] == False:
            return
        print("\tOperation: {}\t Dolars to sell: {}\tCrypto to sell: {}".format(self.strategyInstructions["operation"],
                                                                                round(self.strategyInstructions["dolarsToSell"],1),
                                                                                round(self.strategyInstructions["cryptoToSell"],3)))
        self.operationInformation["Operation"] = self.strategyInstructions["operation"]
        if self.strategyInstructions["operation"] == "Buy":
            self.buy()

        elif self.strategyInstructions["operation"] == "Sell":
            self.sell()
        
    def buy(self):
        self.manageBeforeExchange()
        self.wallet["dolars"] -= self.strategyInstructions["dolarsToSell"]
        self.wallet["crypto"] += (self.strategyInstructions["dolarsToSell"] / self.currentPrice)*(1-self.inputInformation.fee) 
        self.manageAfterExchange()

    def manageBeforeExchange(self):
        dateOfBuy = self.lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        self.operationInformation["Date"] = dateFormatted
        self.operationInformation["Price"] = self.currentPrice
        self.operationInformation["DolarsBeforeOperation"]  = self.wallet["dolars"]
        self.operationInformation["CryptoBeforeOperation"]  = self.wallet["crypto"]
            
    def manageAfterExchange(self):
        self.operationInformation["CryptoAfterOperation"] = self.wallet["crypto"]
        self.operationInformation["DolarsAfterOperation"] = self.wallet["dolars"]
        self.operationInformation["Trend"] = self.strategy.lastOpenTrend
        self.operationInformation["SopLoss"] = self.strategy.stopLoss
        self.operationInformation["TakeProfit"] = self.strategy.takeProfitPrice
        self.operationInformation["Exposition"] = self.exposition
        self.operationInformation["RSI"] = self.indicators.RSI
        self.operationInformation["EMA10"] = self.indicators.EMA10
        self.operationInformation["EMA20"] = self.indicators.EMA20
        self.operationInformation["EMA200"] = self.indicators.EMA200
        self.operationInformation["MACD"] = self.indicators.MACD
        self.operationInformation["minimalLowestPrice"] = self.indicators.minimalLowestPrice
        self.operationInformation["maximalHighestPrice"] = self.indicators.maximalHighestPrice
        self.operationInformation["ATR"] = self.indicators.ATR
        self.operationInformation["Stochastic"] = self.indicators.stochastic
        self.operationsRepository.append(self.operationInformation)
        self.operationInformation = {}
        self.exposition = 0


    def addTradesFromCurrentStrategy(self):
        operationsCount = len(self.operationsRepository)
        trades = operationsCount // 2
        for tradeIndex in range(trades):
            trade = {}
            openOperation = self.operationsRepository[2* tradeIndex]
            closeOperation = self.operationsRepository[2* tradeIndex + 1]
            if openOperation["Operation"] == "Buy":
                buy = openOperation
                sell = closeOperation
            else:
                buy = closeOperation
                sell = openOperation
            trade["OpenDate"] = openOperation["Date"]
            trade["CloseDate"] = closeOperation["Date"]
            trade["BuyPrice"] = buy["Price"]
            trade["SellPrice"] = sell["Price"]
            trade["OperationType"] = openOperation["Operation"] + closeOperation["Operation"]
            trade["DolarsBeforeOperation"] = openOperation["DolarsBeforeOperation"]
            trade["CryptoBeforeOperation"] = openOperation["CryptoBeforeOperation"]
            trade["DolarsAfterOperation"] = closeOperation["DolarsAfterOperation"]
            trade["CryptoAfterOperation"] = closeOperation["CryptoAfterOperation"]
            trade["Exposition"] = openOperation["Exposition"] + closeOperation["Exposition"]
            trade["NetProfitDolars"] = trade["DolarsAfterOperation"] - trade["DolarsBeforeOperation"]
            trade["NetProfitCrypto"] = trade["CryptoAfterOperation"] - trade["CryptoBeforeOperation"]
            if trade["DolarsBeforeOperation"] == 0:
                trade["PercentageProfitDolars"] = 0
            else:
                trade["PercentageProfitDolars"] = trade["NetProfitDolars"] / trade["DolarsBeforeOperation"]
            if trade["CryptoBeforeOperation"] == 0:
                trade["PercentageProfitCrypto"] = 0
            else:
                trade["PercentageProfitCrypto"] = trade["NetProfitCrypto"] / trade["CryptoBeforeOperation"]
            trade["Winner"] = self.calculateWinner(trade["NetProfitDolars"] + trade["NetProfitCrypto"])
            trade["StrategyUsed"] = self.strategy.codeName
            trade["TimeIntervalinMinutes"] = self.timeInterval
            trade["CryptoUsed"] = self.coinSymbol
            self.saveTradeInformations(trade)
        self.updateStrategySummary()
        operations = pd.DataFrame(self.operationsRepository)  
        operations.to_excel(self.writer, sheet_name="{}_{}_{}".format(self.strategy.codeName,self.coinSymbol,self.timeInterval))
        self.operationsRepository = []
    
    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0
    
    def saveTradeInformations(self, trade):
        self.tradesRepository.append(trade)
        return
        print("   Trade Closed - NetProfits: \t{} USD \t {} Crypto  \t-  Exposition: {}".format(round(trade["NetProfitDolars"],3),
                                                                                            round(trade["NetProfitCrypto"],3),
                                                                                            trade["Exposition"]))
    
    def updateStrategySummary(self):
        self.strategySummary["FinalPrice"] = self.currentPrice
        self.strategySummary["FinalDolars"] = self.wallet["dolars"]
        self.strategySummary["FinalCrypto"] = self.wallet["crypto"]
        self.strategySummary["OperationsCount"] = len(self.operationsRepository)
        self.strategySummary["WinRate"] = None
        self.strategySummary["ExpositionMean"] = None
        self.strategySummary["HoldBenchmark"] = (self.strategySummary["FinalPrice"] - self.strategySummary["InitialPrice"]) / self.strategySummary["InitialPrice"]
        self.strategySummary["Profit_%_Dolars"] = (self.strategySummary["FinalDolars"] + self.strategySummary["FinalCrypto"] * self.strategySummary["FinalPrice"] - self.strategySummary["InitialDolars"] - self.strategySummary["InitialCrypto"]* self.strategySummary["InitialPrice"]) / self.strategySummary["InitialDolars"]
        self.strategySummary["Profit_%_Crypto"] = (self.strategySummary["FinalCrypto"] + self.strategySummary["FinalDolars"] / self.strategySummary["FinalPrice"] - self.strategySummary["InitialCrypto"] - self.strategySummary["InitialDolars"] / self.strategySummary["InitialPrice"]) / (self.strategySummary["InitialDolars"] / self.strategySummary["InitialPrice"])
        expositionSum = 0
        winners = 0
        trades = 0
        for iteration, operation in enumerate(self.operationsRepository):
            expositionSum += operation["Exposition"]
            if iteration % 2 == 0:
                continue
            trades += 1
            dolarsBefore = self.operationsRepository[iteration-1]["DolarsBeforeOperation"] + self.operationsRepository[iteration-1]["CryptoBeforeOperation"] * self.operationsRepository[iteration-1]["Price"]
            dolarsAfter = self.operationsRepository[iteration]["DolarsBeforeOperation"] + self.operationsRepository[iteration]["CryptoBeforeOperation"] * self.operationsRepository[iteration]["Price"]
            profit = dolarsAfter - dolarsBefore
            winners += self.calculateWinner(profit)
        if trades > 0:
            self.strategySummary["WinRate"] = winners/trades

        if self.strategySummary["OperationsCount"] > 0:
            self.strategySummary["ExpositionMean"] = expositionSum / len(self.operationsRepository)
        
        self.strategySummariesRepository.append(self.strategySummary)
        
    def sell(self):
        self.manageBeforeExchange()
        self.wallet["crypto"] -= self.strategyInstructions["cryptoToSell"]
        self.wallet["dolars"] += self.strategyInstructions["cryptoToSell"] * self.currentPrice * (1-self.inputInformation.fee)
        self.manageAfterExchange()
        self.checkIfBadTradingLimitMet()

    def checkIfBadTradingLimitMet(self):
        if self.wallet["dolars"] < self.inputInformation.minDollarsToTradeInBinance:
            print('Horrible results. Aborting trades.')
            self.withdraw = True

    def resetEnvironment(self): 
        self.exposition = 0
        self.wallet = {"dolars": self.inputInformation.initialDolars, "crypto": 0}
        self.strategy.resetEnvironment()
        self.operationInformation = {}
        self.strategySummary = {}
    
    def exportResults(self):
        backtestResults = pd.DataFrame(self.tradesRepository)
        summaryResults =pd.DataFrame(self.strategySummariesRepository)
        backtestResults.to_excel(self.writer, sheet_name="Trades")
        summaryResults.to_excel(self.writer, sheet_name="Summary")
        self.writer.save()

backtest = Backtest()
backtest.execute()
