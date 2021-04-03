from BasicMomentumTradeStategy import BasicMomentumTradeStategy
from BinancePriceManager import BinancePriceManager
import json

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
    newCandle = jsonMessage['k']
    tradeStategy.manageNewCandle(newCandle)
    print("Current RSI: {}".format(tradeStategy.RSI))
    if tradeStategy.shouldItBuy() == True :
        if tradeStategy.hasAlreadyBought == False:
            print("##### Comprar ######")
            tradeStategy.hasAlreadyBought = True

    elif tradeStategy.shouldItSell() == True :
        if tradeStategy.hasAlreadyBought == False:
            print("##### Vender ######")
            tradeStategy.hasAlreadyBought = False


            
conectionManager = ConectionManager()
binancePriceManager = BinancePriceManager(conectionManager)
tradeStategy = BasicMomentumTradeStategy(binancePriceManager)



