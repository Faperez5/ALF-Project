import pandas as pd
import dateparser


class OutputCoordinator:

    def __init__(self):
        self.strategySummary = {}
        self.strategySummariesRepository = []
        self.operationInformation = {}
        self.operationsRepository = []
        self.tradesRepository = []
        self.allOperations = []
        self.writer = pd.ExcelWriter('resultsFromBacktest.xlsx', engine='xlsxwriter')
    
    def intializeStrategySummary(self, strategy, wallet, coinSymbol, timeInterval):
        self.strategySummary["Strategy"] = strategy.codeName
        self.strategySummary["Coin"] = coinSymbol
        self.strategySummary["TimeInterval"] = timeInterval
        self.strategySummary["InitialPrice"] = None
        self.strategySummary["InitialDolars"] = wallet["dolars"]
        self.strategySummary["InitialCrypto"] = wallet["crypto"]
    
    def setInitialStrategyPrice(self, newCandle):
        if self.strategySummary["InitialPrice"] == None:
            self.strategySummary["InitialPrice"] = float(newCandle["open"])

    
    def manageBeforeExchange(self, wallet, lastCandle, currentPrice, strategyInstructions):
        dateOfBuy = lastCandle["close_time"]
        dateFormatted = dateparser.parse(str(dateOfBuy))
        self.operationInformation["Operation"] = strategyInstructions["operation"]
        self.operationInformation["Date"] = dateFormatted
        self.operationInformation["Price"] = currentPrice
        self.operationInformation["DolarsBeforeOperation"]  = wallet["dolars"]
        self.operationInformation["CryptoBeforeOperation"]  = wallet["crypto"]
    
    def manageAfterExchange(self, wallet, indicators, strategy, exposition):
        self.operationInformation["CryptoAfterOperation"] = wallet["crypto"]
        self.operationInformation["DolarsAfterOperation"] = wallet["dolars"]
        self.operationInformation["Trend"] = strategy.lastOpenTrend
        self.operationInformation["Strategy"] = strategy.codeName
        self.operationInformation["SopLoss"] = strategy.stopLoss
        self.operationInformation["TakeProfit"] = strategy.takeProfitPrice
        self.operationInformation["Exposition"] = exposition
        self.operationInformation["RSI"] = indicators.RSI
        self.operationInformation["EMA10"] = indicators.EMA10
        self.operationInformation["EMA20"] = indicators.EMA20
        self.operationInformation["EMA200"] = indicators.EMA200
        self.operationInformation["MACD"] = indicators.MACD
        self.operationInformation["minimalLowestPrice"] = indicators.minimalLowestPrice
        self.operationInformation["maximalHighestPrice"] = indicators.maximalHighestPrice
        self.operationInformation["ATR"] = indicators.ATR
        self.operationInformation["Stochastic"] = indicators.stochastic
        self.operationsRepository.append(self.operationInformation)
        self.operationInformation = {}
        self.exposition = 0
    
    def accountStrategyTrades(self, strategy, timeInterval, coinSymbol, finalPrice, wallet):
        self.addTradesFromCurrentStrategy(strategy, timeInterval, coinSymbol)
        self.updateStrategySummary(finalPrice, wallet)
        self.resetOperations(strategy)

    def addTradesFromCurrentStrategy(self, strategy, timeInterval, coinSymbol):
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
            trade["StrategyUsed"] = strategy.codeName
            trade["TimeIntervalinMinutes"] = timeInterval
            trade["CryptoUsed"] = coinSymbol
            self.saveTradeInformations(trade)   

    def calculateWinner(self,profit):
        if profit > 0:
            return 1
        return 0
    
    def saveTradeInformations(self, trade):
        self.tradesRepository.append(trade)

    def updateStrategySummary(self, finalPrice, wallet):
        self.strategySummary["FinalPrice"] = finalPrice
        self.strategySummary["FinalDolars"] = wallet["dolars"]
        self.strategySummary["FinalCrypto"] = wallet["crypto"]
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
    
    def resetOperations(self, strategy):
        self.allOperations += self.operationsRepository
        self.operationsRepository = []
    
    def reset(self):
        self.operationInformation = {}
        self.strategySummary = {}
    
    def setFee(self, fee):
        self.fee = fee
    
    def getDataOnTableauFormat(self):
        currentStrategy  = None
        cryptoOnLastTrade = None
        repositoryOfExtendedTrades = []
        for trade in self.tradesRepository:
            newStrategyIsUsed = currentStrategy != trade["StrategyUsed"]
            if newStrategyIsUsed:
                currentStrategy = trade["StrategyUsed"]
                cryptoOnLastTrade = (1- self.fee) * trade["DolarsBeforeOperation"] / trade["BuyPrice"]
                continue
            extendedTrade = trade
            cryptoOnCurrentTrade = (1- self.fee) * trade["DolarsBeforeOperation"] / trade["BuyPrice"]
            extendedTrade["CryptoOnLastTrade"] = cryptoOnLastTrade
            extendedTrade["CryptoOnCurrentTrade"] = cryptoOnCurrentTrade
            extendedTrade["NetProfitCrypto"] = cryptoOnCurrentTrade - cryptoOnLastTrade
            extendedTrade["PercentageProfitCrypto"] = extendedTrade["NetProfitCrypto"] / cryptoOnLastTrade
            repositoryOfExtendedTrades.append(extendedTrade)
            cryptoOnLastTrade = cryptoOnCurrentTrade
        return pd.DataFrame(repositoryOfExtendedTrades)

    
    def exportResultsToExcel(self):
        backtestResults = pd.DataFrame(self.tradesRepository)
        summaryResults = pd.DataFrame(self.strategySummariesRepository)
        operations = pd.DataFrame(self.allOperations)  
        tableauResults = self.getDataOnTableauFormat()
        summaryResults.to_excel(self.writer, sheet_name="Summary")
        operations.to_excel(self.writer, sheet_name= "Operations")
        backtestResults.to_excel(self.writer, sheet_name="Trades")
        tableauResults.to_excel(self.writer, sheet_name="Tableau_Input")
        self.writer.save()