import runway as r
class Airport:
    def __init__(self, inboundRate, outboundRate, numRunways):
        self.inboundFlowRate = inboundRate
        self.outboundFlowRate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holdingPattern 
        self.takeOffQueue

    def createRunways(self, numRunways):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", r.RunwayMode.MIXED_MODE,r.RunwayStatus.AVAILABLE))
        return runways
    
    # def change_runway_setting(runway number, mode)
    


    
    def addFlight(self, f):
        print("add flight")
    
    def tick(self):
        print("tick")
    
    def generateReport(self):
        print("Report")

    def processArrivals(self):
        print("Arrivals processing")

    def processDepartures(self):
        print("Departures processing")
