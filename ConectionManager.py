import websocket
import json
from BinancePriceManager import BinancePriceManager
from TradeStategy import TradeStategy

class ConectionManager:

    def __init__(self):
        self.messageFromBinance = None
        self.coinSymbol ="ethusdt"
        self.timeInterval = "1m"
        self.socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(self.coinSymbol,
                                                                                 self.timeInterval)

def on_open(ws):
    print("Opened conection")

def on_close(ws):
    print("Closed conection")

def on_message(ws,message):
    jsonMessage = json.loads(message)
    candleInformation = jsonMessage['k']
    candelIsClosed = candleInformation['x']
    if candelIsClosed == True :
        closePrice = float(candleInformation['c'])
        print("\tNew price = {}".format(closePrice))
        binancePriceManager.addNewClosingPrice(closePrice)
        tradeStategy.updateRSI()
    print("Current RSI: {}".format(tradeStategy.RSI))
    if tradeStategy.shouldItBuy() == True :
        print("##### Comprar ######")

    if tradeStategy.shouldItSell() == True :
        print("########## Vender ##########3")


conectionManager = ConectionManager()
binancePriceManager = BinancePriceManager(conectionManager)
global tradeStategy
tradeStategy = TradeStategy(binancePriceManager)



