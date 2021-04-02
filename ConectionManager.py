import websocket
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
    print("recieved message")
    #jsonMessage = json.loads(message)
