from Strategies.Adaptative_Stochastic import Adaptative_Stochastic
from Strategies.EMA_TakeProfit import EMA_TakeProfit
from Strategies.StochasticStrategy import StochasticStrategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="eth"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '15m'
        self.strategy = EMA_TakeProfit(gammaBull=0.9, gammaBear = 0.5) 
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
        self.listOfStrategies = [ Adaptative_Stochastic(NBull=1,NBear=1,MBull=1,MBear=1)]



  