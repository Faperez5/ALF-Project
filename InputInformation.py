from MomentumStategy import MomentumStategy

class InputInformation:

    def __init__(self):
        self.coinSymbol ="adausdt"
        self.timeInterval = "1m"
        self.initialDate = 'seven days ago'
        self.finalDate = 'today'
        self.dolarsAvailable = 100
        self.fee = 0.001
        self.cryptoList = ['adausdt']
        self.listOfStrategys = [MomentumStategy(30,70),MomentumStategy(20,50)]

  