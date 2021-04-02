from binance.client import Client
import pandas as pd
from datetime import datetime

class BinancePricesManager:

    def __init__(self):
        self.pkey = 'q19l8S9sSSPxO5XQ7HanjXb0AYMxgTCoOYHdo3MmOyRYChkiiNodgOSiwy5fMz6Y'
        self.skey = 'Qheu1QpDdIgPyxWl0WWEZbZF2iPoZpMIhedJzNlcFfSr015wF5gbgsyDM2q5q6ZQ'
        self.client = Client(api_key=self.pkey,api_secret=self.skey)
        self.currentCoin = 'ADAUSDT'

    def getHistoricalData(self):
        final_date=[]
        candles=self.client.get_klines(symbol=self.currentCoin, interval=Client.KLINE_INTERVAL_5MINUTE)
        candlesDataFrame=pd.DataFrame(candles)
        for date in candlesDataFrame[0].unique():
            final_date.append(datetime.fromtimestamp(int(date)/1000))
        candlesDataFrame.pop(0)
        candlesDataFrame.pop(11)
        finalDateDataFrame=pd.DataFrame(final_date)
        finalDateDataFrame.columns=["date"]
        outputDataFrame=candlesDataFrame.join(finalDateDataFrame)
        outputDataFrame.set_index('date',inplace=True)
        outputDataFrame.columns=['open','high','low','close','volume','close_time','asset_volume','trade_number','taker_buy_base','taker_buy_quote']
        return outputDataFrame
