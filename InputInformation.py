from Strategies.Adaptative_Stochastic import Adaptative_Stochastic
from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy
from Strategies.HybridStrategy import HybridStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="eth"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '1m'
        self.strategy =  HybridStrategy()
        self.isSimulation = False
        self.coinstoTrade = 100

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'may 20, 2021 '
        self.finalDate = 'july 20, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ Adaptative_Stochastic(NBull=2,NBear=2,MBull=0.3,MBear=0.3),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=0.3,MBear=0.3),
        Adaptative_Stochastic(NBull=3,NBear=3,MBull=0.3,MBear=0.3),
        Adaptative_Stochastic(NBull=4,NBear=4,MBull=0.3,MBear=0.3),
        Adaptative_Stochastic(NBull=6,NBear=6,MBull=0.3,MBear=0.3),
        Adaptative_Stochastic(NBull=4,NBear=4,MBull=0.1,MBear=0.1)
        ]



  