import pygsheets
import pandas as pd
from datetime import datetime


class GoogleSheet:

    def __init__(self):
        self.jsonFile = 'googleDrive'
        self.fileName = 'Alf_Testing'
        self.connect()

    def connect(self):
        self.googleSheet = pygsheets.authorize(service_file= self.jsonFile +  '.json')
        self.excel = self.googleSheet.open(self.fileName)
        self.operations = self.excel[0]
        self.logs = self.excel[1]
    
    def addLog(self, message):
        print(message)
        currentLogs = self.readSheet("Logs")
        now = datetime.now()
        newLog = {"Date": now , "Message": str(message)}
        newRow = pd.json_normalize(newLog)
        mergedLogs = pd.concat([currentLogs, newRow])
        self.writeSheet(mergedLogs, "Logs")

    def readSheet(self, sheetName):
        rawValues = self.retriveAllValues(sheetName)
        cleanedValues = [[item for item in unique_list if item ]for unique_list in rawValues]
        matrix = [i for i in cleanedValues if i != []]
        if matrix == []:
            df =  pd.DataFrame()
        else:
            df = pd.DataFrame(matrix[1:], columns = matrix[0] )
        return df 

    def retriveAllValues(self, sheetName):
        if sheetName == "Logs":
            rawValues = self.logs.get_all_values()
        elif sheetName == "Operations":
            rawValues = self.operations.get_all_values()
        return rawValues


    def addOperation(self, response, price):
        currentOperations = self.readSheet("Operations")
        newOperation = pd.json_normalize(response)
        
        date = datetime.fromtimestamp(int(response["transactTime"]+1)/1000)
        newOperation.insert(0,"Date",date )
        newOperation.insert(1,"PriceObserved", price )
        mergedOperations = pd.concat([currentOperations, newOperation])

        self.writeSheet(mergedOperations, "Operations")
    

    def writeSheet(self, data, sheetName):
        originCells = (1,1)
        if sheetName == "Operations":
            self.operations.set_dataframe(data, originCells)
        elif sheetName == "Logs":
            self.logs.set_dataframe(data, originCells)