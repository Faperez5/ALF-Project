from Strategies.EMA_TakeProfit import EMA_TakeProfit

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.firstCoin ="eth"
        self.secondCoin ="usdt"
        self.coinSymbol = self.firstCoin + self.secondCoin
        self.timeInterval = '1m'
        self.strategy = EMA_TakeProfit(0.5)
        self.isSimulation = True
        self.coinstoTrade = 100

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["15m"]
        self.initialDate = 'april 01, 2021 '
        self.finalDate = 'april 25, 2021'
        self.initialDolars = 100
        self.fee = 0.001
        self.cryptoList = ['ethusdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [  EMA_TakeProfit(1) , EMA_TakeProfit(0.5)]



  