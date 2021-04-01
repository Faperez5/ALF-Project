import websocket
import json
from binance.client import Client
import pandas as pd
from datetime import datetime

class InputManager:
    def __init__(self):
        self.json = None
        self.var = ""

    def on_open(ws):
        print("opened")

    def on_close(ws):
        print("closed")

    def on_message(ws,message):
        print("recieved message")
    """

    coinSymbol ="ethusdt"
    timeInterval = "1m"
    socketSource = "wss://stream.binance.com:9443/ws/{}@kline_{}".format(coinSymbol, timeInterval)

    ws = websocket.WebSocketApp(socketSource, on_open=on_open , on_close=on_close, on_message=on_message)
    ws.run_forever()
    """

def binance_price():
    #API keys
    pkey='q19l8S9sSSPxO5XQ7HanjXb0AYMxgTCoOYHdo3MmOyRYChkiiNodgOSiwy5fMz6Y'
    skey='Qheu1QpDdIgPyxWl0WWEZbZF2iPoZpMIhedJzNlcFfSr015wF5gbgsyDM2q5q6ZQ'
    #Access to binance API
    client=Client(api_key=pkey,api_secret=skey)
    ##Get data# from API as pandas dataframe###
    candles=client.get_klines(symbol='ADAUSDT',interval=Client.KLINE_INTERVAL_5MINUTE)
    df_candles=pd.DataFrame(candles)
    #Transform date into a readable format
    final_date=[]
    for date in df_candles[0].unique():
        readable=datetime.fromtimestamp(int(date)/1000)
        final_date.append(readable)
    #pop useless columns
    df_candles.pop(0)
    df_candles.pop(11)
    #column of all transformed dates
    df_final_date=pd.DataFrame(final_date)
    df_final_date.columns=["date"]
    
    final_df=df_candles.join(df_final_date)
    final_df.set_index('date',inplace=True)
    
    final_df.columns=['open','high','low','close','volume','close_time','asset_volume','trade_number','taker_buy_base','taker_buy_quote']
    return print(final_df)

binance_price()