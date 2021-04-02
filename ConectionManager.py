import websocket
import json

def on_open(ws):
    print("Opened conection")

def on_close(ws):
    print("Closed conection")

def on_message(ws,message):
    print("recieved message")
    jsonMessage = json.loads(message)

coinSymbol ="ethusdt"
timeInterval = "1m"
socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(coinSymbol, timeInterval)

ws = websocket.WebSocketApp(socketSource, on_open = on_open, 
                                            on_close = on_close,
                                            on_message = on_message)
ws.run_forever()

