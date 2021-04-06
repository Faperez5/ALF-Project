from ApiKeyInformation import apiKey,secretKey
from InputInformation import InputInformation
from binance.client import Client
from datetime import datetime, date, timezone
import pandas as pd
import dateparser

class MarketInformation():

    def __init__(self):
        self.inputInformation = InputInformation()
        self.client = Client(api_key=apiKey,api_secret=secretKey)
        self.historicalData = None
        self.closingPrices = None
        self.updateHistoricalData()
        self.setInitialClosingPrices()

    def updateHistoricalData(self):
        candles=self.client.get_klines(symbol=self.inputInformation.coinSymbol.upper(), 
                                            interval=self.inputInformation.timeInterval)
        candlesDataFrame=pd.DataFrame(candles)

        closingTimeDataFrame = self.getClosingTimeFromCandles(candlesDataFrame)
        candlesDataFrame.pop(0)
        candlesDataFrame.pop(11)
        self.historicalData = candlesDataFrame.join(closingTimeDataFrame)
        self.historicalData.set_index('date',inplace=True)
        self.historicalData.columns=['open','high','low','close',
                                    'volume','close_time','asset_volume',
                                    'trade_number','taker_buy_base','taker_buy_quote']
    
    def getClosingTimeFromCandles(self,candlesDataFrame):
        closingTimeStamps=[]
        for date in candlesDataFrame[0].unique():
            readable=datetime.fromtimestamp(int(date)/1000)
            closingTimeStamps.append(readable)
        closingTimeDataFrame=pd.DataFrame(closingTimeStamps)
        closingTimeDataFrame.columns=["date"]
        return closingTimeDataFrame
    
    def setInitialClosingPrices(self):
        closingPricesObject = map(lambda x: float(x) ,self.historicalData["close"])
        self.closingPrices = pd.DataFrame(closingPricesObject)

    def addNewClosingPrice(self,newPrice):
        self.closingPrices.loc[len(self.closingPrices.index)] = newPrice
    
    def getClosingPricesBetweenDates(self, intialDate, finalDate):
        finalPrices =[]
        dateTime1 = dateparser.parse(intialDate)
        dateTime2 = dateparser.parse(finalDate)
        timeStamp1 = int(datetime.timestamp(dateTime1) * 1000)
        timeStamp2 = int(datetime.timestamp(dateTime2) * 1000)
        timeDurationinHours = (timeStamp2 -timeStamp1) /1000 / 3600

        candles=self.client.get_historical_klines(symbol=self.inputInformation.coinSymbol.upper(), 
                                            interval=self.inputInformation.timeInterval,
                                            start_str = str(timeStamp1),
                                            end_str = str(timeStamp2),
                                            limit= 1000)
        for candle in candles:
            price = float(candle[4])
            finalPrices.append(price)
            
        return finalPrices , timeDurationinHours
