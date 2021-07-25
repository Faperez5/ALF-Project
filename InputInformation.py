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
        self.listOfStrategies = [ Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=1,MBear=1),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=1.5,MBear=1.5),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=2,MBear=2),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=2.5,MBear=2.5),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=3,MBear=3),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=4,MBear=4),
        Adaptative_Stochastic(NBull=2.5,NBear=2.5,MBull=5,MBear=5)        
        ]



  