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
<<<<<<< HEAD
        self.initialDate = 'febrero 17, 2021 '
        self.finalDate = 'junio 17, 2021'
=======
        self.initialDate = 'february 10, 2021 '
        self.finalDate = 'june 18, 2021'
>>>>>>> 7eeb338 (added changes)
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ Adaptative_Stochastic(NBull=2,NBear=2,MBull=3,MBear=3),
        Adaptative_Stochastic(NBull=3,NBear=3,MBull=3,MBear=3),
        Adaptative_Stochastic(NBull=5,NBear=5,MBull=3,MBear=3),
        Adaptative_Stochastic(NBull=5,NBear=5,MBull=2,MBear=2)]



  