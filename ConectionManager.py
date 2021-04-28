from MomentumStategy import MomentumStategy
from EMAStrategy import TendencyEMAStategy
from InputInformation import InputInformation
from MarketData import MarketData
from MarketIndicators import MarketIndicators
import json
import websocket
import pandas as pd
from datetime import datetime

class ConectionManager:

    def __init__(self):
        self.inputInformation = InputInformation()
        self.strategy = TendencyEMAStategy()
        self.marketData = MarketData()
        self.indicators = MarketIndicators(self.marketData)
        self.collectedCandles = self.marketData.closingPrices
        self.indicators.updateAllIndicators(self.collectedCandles, self.marketData.lowestPrices, self.marketData.highestPrices)
        self.socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(self.inputInformation.coinSymbol,
                                                                                 self.inputInformation.timeInterval)
        self.ws = websocket.WebSocketApp(self.socketSource,
                    on_message = lambda ws,msg: self.on_message(ws, msg),
                    on_error   = lambda ws,msg: self.on_error(ws, msg),
                    on_close   = lambda ws:     self.on_close(ws),
                    on_open    = lambda ws:     self.on_open(ws))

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
            readableDate=datetime.fromtimestamp(int(timeofClose+1)/1000)
            self.collectedCandles.loc[readableDate] = closePrice
            self.marketData.lowestPrices.loc[readableDate] = lowestPrice
            self.marketData.highestPrices.loc[readableDate] = highestPrice
            self.indicators.updateAllIndicators(self.collectedCandles,self.marketData.lowestPrices,self.marketData.highestPrices)
            print(self.indicators)

        
    def on_close(self, ws):
        print("\nClosed conection")
    
    def executeTradeLogic(self):
        lastLowestPrice = self.marketData.lastClosedCandle['l']
        if self.strategy.isPriceUnderStopLoss(lastLowestPrice,self.indicators):
            print('### STOP LOSS: SELL ALL ###')

        elif self.strategy.shouldItBuy(self.indicators) == True :
            print('###ALF HAS BOUGHT {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
            print("Date of purchase: {}".format(self.collectedCandles.index[-1]))
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = True

        elif self.strategy.shouldItSell(self.indicators) == True :
            print('###ALF HAS SOLD {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
            print("Date of sale: {}".format(self.collectedCandles.index[-1]))
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = False


