from MomentumStategy import MomentumStategy
from InputInformation import InputInformation
import json
import websocket

class ConectionManager:

    def __init__(self):
        self.inputInformation = InputInformation()
        self.strategy = MomentumStategy()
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
        self.strategy.manageNewCandle(newCandle)
        self.executeTradeLogic()
        
    
    def on_close(self, ws):
        print("Closed conection")
    
    def executeTradeLogic(self):
        print("Current RSI: {}".format(self.strategy.RSI))
        if self.strategy.shouldItBuy() == True :
            print("##### Comprar ######")
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = True

        elif self.strategy.shouldItSell() == True :
            print("##### Vender ######")
            #TO DO: execute operation with Binance Client
            self.strategy.hasAlreadyBought = False