from MarketData import MarketData
from InputInformation import InputInformation
from MarketIndicators import MarketIndicators

import json
import websocket
import pandas as pd
from datetime import datetime

class ConectionManager:

    def __init__(self):
        self.inputInformation = InputInformation()
        self.strategy = self.inputInformation.strategy
        self.marketData = MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.collectedCandles = self.marketData.closingPrices
        self.currentPrice = self.collectedCandles[-1]
        self.indicators.updateAllIndicators(self.collectedCandles, self.marketData.lowestPrices, self.marketData.highestPrices)
        self.chooseSocketSource()
        self.buy_order = {}
        self.sell_order = {}
        self.ws = websocket.WebSocketApp(self.socketSource,
                    on_message = lambda ws,msg: self.on_message(ws, msg),
                    on_error   = lambda ws,msg: self.on_error(ws, msg),
                    on_close   = lambda ws:     self.on_close(ws),
                    on_open    = lambda ws:     self.on_open(ws))
        
        self.wallet = {"dolars":float(self.marketData.client.get_asset_balance(asset='USDT')['free']),
        "crypto": float(self.marketData.client.get_asset_balance(asset=self.inputInformation.coinSymbol[0:3].upper())['free'])}
        self.initializeWallet()
        print(self.wallet)
        self.strategyInstructions = self.strategy.execute(self.indicators,self.currentPrice,self.wallet)
    def chooseSocketSource(self):
        if not self.inputInformation.isSimulation:
            self.socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(self.inputInformation.coinSymbol,
                                                                                 self.inputInformation.timeInterval)
        else:
            self.socketSource = "wss://testnet.binance.vision/ws/{}@kline_{}".format(self.inputInformation.coinSymbol,
                                                                                 self.inputInformation.timeInterval)
    def initializeWallet(self):
        if self.wallet["crypto"]>0:
            try:
                self.sell_order = self.marketData.client.create_order(symbol=self.inputInformation.coinSymbol.upper(), side='SELL', type='MARKET', quantity=str(self.wallet["crypto"]))
                self.wallet = {"dolars":float(self.marketData.client.get_asset_balance(asset='USDT')['free']),
            "crypto": float(self.marketData.client.get_asset_balance(asset=self.inputInformation.coinSymbol[0:3].upper())['free'])}
                print(self.sell_order)
            except:
                print('error')
    def on_error(self, ws, error):
        print(error)

    def on_open(self,ws):
        print("\nOpened conection")

    def on_message(self, ws, message):
        jsonMessage = json.loads(message)
        newCandle = jsonMessage['k']
        self.manageNewCandle(newCandle)
        self.executeTradeLogic()

    def manageNewCandle(self,newCandle):
        candleIsClosed = newCandle['x']
        if candleIsClosed == True :
            print("\nNew Candle")
            self.marketData.lastClosedCandle = newCandle
            closePrice = float(newCandle['c'])
            lowestPrice = float(newCandle['l'])
            highestPrice = float(newCandle['h'])
            timeofClose = newCandle['T']
            readableDate = datetime.fromtimestamp(int(timeofClose+1)/1000)
            self.collectedCandles.loc[readableDate] = closePrice
            self.marketData.lowestPrices.loc[readableDate] = lowestPrice
            self.marketData.highestPrices.loc[readableDate] = highestPrice
            self.indicators.updateAllIndicators(self.collectedCandles,self.marketData.lowestPrices,self.marketData.highestPrices)
            print(self.indicators)

        
    def on_close(self, ws):
        print("\nClosed conection")
    
    def executeTradeLogic(self):
        self.strategyInstructions = self.strategy.execute(self.indicators, self.currentPrice, self.wallet)
        try:

            if self.strategyInstructions['operation']== "Buy" :
                print('###ALF HAS BOUGHT {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
                print("Date of purchase: {}".format(self.collectedCandles.index[-1]))
                self.buy_order = self.marketData.client.create_test_order(symbol=self.inputInformation.coinSymbol.upper(), side='BUY', type='MARKET', quantity=self.strategy.response['dolarsToSell'])
                self.wallet = {"dolars":float(self.marketData.client.get_asset_balance(asset='USDT')['free']),
        "crypto": float(self.marketData.client.get_asset_balance(asset=self.inputInformation.coinSymbol[0:3].upper())['free'])}
                print(self.buy_order)

            elif self.strategyInstructions['operation']== "Sell" :
                print('###ALF HAS SOLD {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
                print("Date of sale: {}".format(self.collectedCandles.index[-1]))
                self.sell_order = self.marketData.client.create_test_order(symbol=self.inputInformation.coinSymbol.upper(), side='SELL', type='MARKET', quantity=self.strategy.response['cryptoToSell'])
                self.wallet = {"dolars":float(self.marketData.client.get_asset_balance(asset='USDT')['free']),
        "crypto": float(self.marketData.client.get_asset_balance(asset=self.inputInformation.coinSymbol[0:3].upper())['free'])}
                print(self.sell_order)
            else:
                print('No transaction')
        except :
            print('error')


