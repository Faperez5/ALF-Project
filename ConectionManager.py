from binance.client import Client
from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators
from GoogleSheet import GoogleSheet
from binance.exceptions import BinanceAPIException, BinanceOrderException
import sys
import json
import websocket
from datetime import datetime
from binance.enums import *

class ConectionManager:

    def __init__(self):
        self.googleSheet = GoogleSheet()
        self.inputInformation = InputInformation()
        self.marketData = MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.strategy = self.inputInformation.strategy
        self.client = self.marketData.client
        self.closingPrices = self.marketData.closingPrices
        self.currentPrice = self.closingPrices[-1]
        self.setWebSocket()    

    def setWebSocket(self):
        source = self.getSocketSource()
        self.ws = websocket.WebSocketApp(source,
                    on_message = lambda ws,msg: self.on_message(ws, msg),
                    on_error   = lambda ws,msg: self.on_error(ws, msg),
                    on_close   = lambda ws:     self.on_close(ws),
                    on_open    = lambda ws:     self.on_open(ws))

    def getSocketSource(self):
        if self.inputInformation.isSimulation:
            socketSource = "wss://testnet.binance.vision/ws/{}@kline_{}".format(self.inputInformation.coinSymbol,
                                                                                 self.inputInformation.timeInterval)
        else:
            socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(self.inputInformation.coinSymbol,
                                                                                    self.inputInformation.timeInterval)
        return socketSource

            
    def updateWallet(self):
        try:
            balances = self.client.get_account()['balances']
            firstCoinName = self.inputInformation.firstCoin.upper()
            secondCoinName = self.inputInformation.secondCoin.upper()

            self.wallet = {'crypto': self.getCurrencyInWallet(firstCoinName, balances),
                            'dolars': self.getCurrencyInWallet(secondCoinName, balances)}
            message = 'wallet: {}'.format(self.wallet)
            self.googleSheet.addLog(message)
        except:
            error  = sys.exc_info()[0]
            message ="Wallet error: {}".format(error)
            self.googleSheet.addLog(message)
        
    def getCurrencyInWallet(self,currencyName, balances):
        for currency in balances:
            if currency['asset'] == currencyName:
                return float(currency['free'])
        message = "Not found currency: {}".format(currencyName)
        self.googleSheet.addLog(message)

    def on_error(self, ws, error):
        message = "Error in connection: {}".format(error)
        self.googleSheet.addLog(message)

    def on_open(self,ws):
        message = "Opened conection"
        self.googleSheet.addLog(message)
        self.updateWallet()
    
    def on_message(self, ws, message):
        try: 
            self.processMessage(message)
        except:
            error  = sys.exc_info()[0]
            message = "on_message error: {}".format(error)
            self.googleSheet.addLog(message)

    def processMessage(self, message):
        jsonMessage = json.loads(message)
        newCandle = jsonMessage['k']
        candleIsClosed = newCandle['x']
        if candleIsClosed == False :
            return
        self.manageNewCandle(newCandle)
        self.executeTradeLogic()

    def manageNewCandle(self, newCandle):
        message = "New Candle: {}".format(newCandle)
        self.googleSheet.addLog(message)
        self.marketData.lastClosedCandle = newCandle
        self.currentPrice = float(newCandle['c'])
        self.updateIndicators(newCandle)
        self.updateWallet()
    
    def updateIndicators(self, newCandle):
        closePrice = float(newCandle['c'])
        lowestPrice = float(newCandle['l'])
        highestPrice = float(newCandle['h'])
        timeofClose = newCandle['T']
        readableDate = datetime.fromtimestamp(int(timeofClose+1)/1000)
        self.closingPrices.loc[readableDate] = closePrice
        self.marketData.lowestPrices.loc[readableDate] = lowestPrice
        self.marketData.highestPrices.loc[readableDate] = highestPrice
        self.indicators.updateAllIndicators(self.closingPrices,self.marketData.lowestPrices,self.marketData.highestPrices)
        message = "RSI: {}".format(self.indicators.RSI)
        self.googleSheet.addLog(message)


    def on_close(self, ws):
        message = "Closed conection"
        self.googleSheet.addLog(message)
    
    def executeTradeLogic(self):
        instruction = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)
        message = "Instruction: {}".format(instruction)
        self.googleSheet.addLog(message)
        if instruction['operation']== "Buy" :
            self.pushBuyOrder(instruction)
            
        elif instruction['operation']== "Sell" :
            self.pushSellOrder(instruction)
            
        else:
            print('No transaction')

    def pushBuyOrder(self, instruction):
        symbol=self.inputInformation.coinSymbol.upper()
        quantity = instruction['dolarsToSell']  
        side='BUY'
        message = "ALF is trying to buy"
        self.googleSheet.addLog(message)
        try:
            order = self.client.create_order(symbol = symbol, side = side, type = 'MARKET', quoteOrderQty = quantity)
            self.googleSheet.addOperation(order, self.currentPrice)
            message = "Alf has bought !!! {}".format(order)
            self.googleSheet.addLog(message)
            
            
        except:
            error  = sys.exc_info()[0]
            message = "pushBuyOrder {}".format(error)
            self.googleSheet.addLog(message)
               

    def pushSellOrder(self, instruction):
        symbol=self.inputInformation.coinSymbol.upper()
        quantity = instruction['cryptoToSell']
        side='SELL'
        message = "ALF is trying to sell"
        self.googleSheet.addLog(message)
        try:
            order = self.client.create_order(symbol = symbol, side = side, type = 'MARKET', quantity = quantity)
            self.googleSheet.addOperation(order, self.currentPrice)
            message = "Alf has sold !!! {}".format(order)
            self.googleSheet.addLog(message)
        except:
            error  = sys.exc_info()[0]
            message = "pushSellOrder {}".format(error)
            self.googleSheet.addLog(message)
