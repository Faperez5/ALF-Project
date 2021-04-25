from MomentumStategy import MomentumStategy

class InputInformation:

    def __init__(self):
        ##ConectionManager Inputs##
        self.coinSymbol ="adausdt"
        self.updateHistoricalInfoTimeInterval = '1m'

        ##Backtest Inputs##
        self.backtestTimeIntervalList = ["1m","3m"]
        self.initialDate = 'seven days ago'
        self.finalDate = 'today'
        self.dolarsAvailable = 100
        self.fee = 0.001
        self.cryptoList = ['adausdt','ethusdt']
        self.listOfStrategies = [MomentumStategy(LowerRSI= 30,UpperRSI= 70),MomentumStategy(LowerRSI= 20,UpperRSI= 50)]

  