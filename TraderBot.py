from ConectionManager import *
from BinancePriceManager import BinancePriceManager
import pandas as pd

conectionManager = ConectionManager()
binancePriceManager = BinancePriceManager(conectionManager)

ws = websocket.WebSocketApp(conectionManager.socketSource, 
                                        on_open = on_open, 
                                        on_close = on_close,
                                        on_message = on_message)
ws.run_forever()

