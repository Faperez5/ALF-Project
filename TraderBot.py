from ConectionManager import conectionManager , on_open, on_close, on_message
import websocket

ws = websocket.WebSocketApp(conectionManager.socketSource, 
                                        on_open = on_open, 
                                        on_close = on_close,
                                        on_message = on_message)
ws.run_forever()