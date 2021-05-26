from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.EMA_Stategy import EMA_Stategy
from Strategies.RSI_EMA_Stategy import RSI_EMA_Stategy
from Strategies.RSI_Stategy import RSI_Stategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.coinSymbol ="ethusdt"
        self.timeInterval = '1m'
        self.strategy = EMA_TakeProfit(0.5)
        self.isSimulation = False
        self.coinstoTrade = 100

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["5m"]
        self.initialDate = 'April 27, 2021 '
        self.finalDate = 'May 12, 2021'
        self.dolarsAvailable = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ EMA_TakeProfit(0.5) , EMA_TakeProfit(1) , EMA_Stategy() ]



  