from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.coinSymbol ="adausdt"
        self.timeInterval = '1m'
        self.strategy = EMA_TakeProfit(gammaBull=1, gammaBear = 0.5)

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'april 01, 2021 '
        self.finalDate = 'april 25, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [   ]
        self.listOfStrategies = [ StochasticStrategy(gammaBull=1, gammaBear = 0.5 , kBull =1 , kBear = 1),
                                    EMA_TakeProfit(gammaBull=1, gammaBear = 0.5)]

        

  