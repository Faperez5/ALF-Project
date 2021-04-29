from MomentumStategy import MomentumStategy
from EMAStrategy import TendencyEMAStategy

class InputInformation:

    def __init__(self):
        ## ConectionManager Inputs ##
        self.coinSymbol ="adausdt"
        self.timeInterval = '1m'

        ## Backtest Inputs ##
        self.backtestTimeIntervalList = ["5m"]
        self.initialDate = 'April 5, 2021 '
        self.finalDate = 'April 19, 2021'
        self.dolarsAvailable = 100
        self.fee = 0.001
        self.cryptoList = ['adausdt']
        self.minDollarsToTradeInBinance = 10
        self.listOfStrategies = [ TendencyEMAStategy(), MomentumStategy(30,70) ]
        self.infiniteTrades = True
        self.profitInPercentage = True

  