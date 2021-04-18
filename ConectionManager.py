from MomentumStategy import MomentumStategy
from InputInformation import InputInformation
from MarketInformation import MarketInformation
from IndicatorsManager import IndicatorsManager
import json
import websocket
import pandas as pd
from datetime import datetime
class ConectionManager:

    def __init__(self):
        self.inputInformation = InputInformation()
        self.strategy = MomentumStategy()
        self.marketInformation = MarketInformation()
        self.indicatorsManager = IndicatorsManager(self.marketInformation)
        self.collectedCandles = self.marketInformation.closingPrices
        self.indicatorsManager.updateRSI(self.collectedCandles)
        print("Initial RSI: {}".format(self.indicatorsManager.RSI))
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
        print("Opened conection")

    def on_message(self, ws, message):
        jsonMessage = json.loads(message)
        newCandle = jsonMessage['k']
        self.manageNewCandle(newCandle)
        self.executeTradeLogic()

    def manageNewCandle(self,newCandle):
        candleIsClosed = newCandle['x']
        if candleIsClosed == True :
            closePrice = float(newCandle['c'])
            timeofClose = newCandle['T']
            readableDate=datetime.fromtimestamp(int(timeofClose+1)/1000)
            self.collectedCandles.loc[readableDate] = closePrice 
            self.indicatorsManager.updateRSI(self.collectedCandles)
            print("Current RSI: {}".format(self.indicatorsManager.RSI))

        
    def on_close(self, ws):
        print("Closed conection")
    
    def executeTradeLogic(self):
        if self.strategy.shouldItBuy(self.indicatorsManager) == True :
            print('###ALF HAS BOUGHT {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
            print("Date of BUY: {}".format(self.collectedCandles.index[-1]))
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = True

        elif self.strategy.shouldItSell(self.indicatorsManager) == True :
            print('###ALF HAS SOLD {}###'.format(self.inputInformation.coinSymbol.upper()[0:3]))
            print("Date of SELL: {}".format(self.collectedCandles.index[-1]))
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = False


