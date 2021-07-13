from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy
from Strategies.Momentum_RSI import Momentum_RSI

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="ada"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '1m'
        self.strategy = Momentum_RSI() 
        self.isSimulation = False
        self.coinstoTrade = 100

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'april 01, 2021 '
        self.finalDate = 'april 25, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['adausdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ Momentum_RSI() ]



  