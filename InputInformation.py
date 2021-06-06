from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy
from Strategies.HybridStrategy import HybridStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.coinSymbol ="adausdt"
        self.timeInterval = '1m'
        self.strategy = EMA_TakeProfit(gammaBull=1, gammaBear = 0.5)

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'enero 17, 2021 '
        self.finalDate = 'today'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['btcusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ StochasticStrategy(gammaBull=1, gammaBear = 0.5 , kBull =1 , kBear = 1),
                                    HybridStrategy(gammaBull=1, gammaBear = 0.5 , kBull =1 , kBear = 1),
                                    EMA_TakeProfit(gammaBull=1, gammaBear = 0.5)]

        

  