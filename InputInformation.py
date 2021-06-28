from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="ada"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '1m'
        self.strategy = StochasticStrategy(gammaBull=0.9, gammaBear = 0.5 , kBull =1.4 , kBear = 1.4)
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
        self.listOfStrategies = [ StochasticStrategy(gammaBull=0.9, gammaBear = 0.5 , kBull =1.4 , kBear = 1.4),
                                    EMA_TakeProfit(gammaBull=1, gammaBear = 0.5)]



  