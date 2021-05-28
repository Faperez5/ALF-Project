from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.EMA_Stategy import EMA_Stategy
from Strategies.RSI_EMA_Stategy import RSI_EMA_Stategy
from Strategies.RSI_Stategy import RSI_Stategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.coinSymbol ="adausdt"
        self.timeInterval = '1m'
        self.strategy = EMA_TakeProfit(0.5)

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'april 01, 2021 '
        self.finalDate = 'april 25, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [  EMA_Stategy() ]

        

  