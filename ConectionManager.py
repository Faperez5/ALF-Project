from binance.client import Client
from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators
from binance.exceptions import BinanceAPIException, BinanceOrderException
import sys
import json
import websocket
from datetime import datetime
from binance.enums import *

class ConectionManager:

    def __init__(self):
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

            self.wallet = {'cypto': self.getCurrencyInWallet(firstCoinName, balances),
                            'dolars': self.getCurrencyInWallet(secondCoinName, balances)}
        except:
            error  = sys.exc_info()[0]
            print("Wallet error", error)
            

        
    def getCurrencyInWallet(self,currencyName, balances):
        for currency in balances:
            if currency['asset'] == currencyName:
                print(' {} quantity: {}'.format(currencyName,float(currency['free'])))
                return float(currency['free'])
        print("Not found currency: " + currencyName)

    def on_error(self, ws, error):
        print("Error in connection: \n", error)

    def on_open(self,ws):
        print("\nOpened conection")
        self.updateWallet()
        
        

    def on_message(self, ws, message):
        try: 
            self.processMessage(message)
        except:
            error  = sys.exc_info()[0]
            print("on_message error: ", error)

    def processMessage(self, message):
        jsonMessage = json.loads(message)
        newCandle = jsonMessage['k']
        candleIsClosed = newCandle['x']
        if candleIsClosed == False :
            return
        self.manageNewCandle(newCandle)
        self.executeTradeLogic()

    def manageNewCandle(self, newCandle):
        print("\nNew Candle")
        #print(newCandle)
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

    def on_close(self, ws):
        print("\nClosed conection")
    
    def executeTradeLogic(self):
        instruction = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)
        print("Instructions: ", instruction)
        if instruction['operation']== "Buy" :
            print('ALF WILL TRY TO BUY')
            self.pushBuyOrder(instruction)
            
        elif instruction['operation']== "Sell" :
            print('ALF WILL TRY TO SELL')
            self.pushSellOrder(instruction)
            
        else:
            print('No transaction')

    def pushBuyOrder(self, instruction):
        symbol=self.inputInformation.coinSymbol.upper()
        quantity = instruction['dolarsToSell']  
        side='BUY'
        try:
            order = self.client.create_order(symbol = symbol, side = side, type = 'MARKET', quoteOrderQty = quantity)
            print(order)
            
            print('SUCCESS ALF BOUGHT')
        except:
            error  = sys.exc_info()[0]
            print("pushBuyOrder", error)       
               

    def pushSellOrder(self, instruction):
        symbol=self.inputInformation.coinSymbol.upper()
        quantity = instruction['cryptoToSell']
        side='SELL'
        try:
            order = self.client.create_order(symbol = symbol, side = side, type = 'MARKET', quantity = quantity)
            print(order)
            print('SUCCESS ALF SOLD')
        except:
            error  = sys.exc_info()[0]
            print("pushSellOrder error: ", error)
