from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy
from Strategies.Momentum_RSI import Momentum_RSI
from Strategies.HybridStrategy import HybridStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="ada"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '1m'
        self.strategy =  HybridStrategy()
        self.isSimulation = False
        self.coinstoTrade = 100

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'febrero 17, 2021 '
        self.finalDate = 'junio 17, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['adausdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ StochasticStrategy(),
                                    HybridStrategy(),
                                    EMA_TakeProfit(),
                                    Momentum_RSI()]



  