
#placeholder
import backend
import flight
import runway as r
class Airport:
    def __init__(self, inboundRate, outboundRate, numRunways):
        self.inboundFlowRate = inboundRate
        self.outboundFlowRate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holdingPattern 
        self.takeOffQueue
        self.landing_size = 0
        self.take_off_size = 0

    def createRunways(self, numRunways):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", r.RunwayMode.MIXED_MODE,r.RunwayStatus.AVAILABLE))
        return runways
    
    # def change_runway_setting(runway number, mode)
    


    
    def addFlight(self, f):
        print("add flight")
    
    def tick(self):
        self.processArrivals()
        self.processDepartures()
        for plane in list(self.holdingPattern): 
            plane.consumeFuel()
            if plane.fuelLevel < 10:
                self.holdingPattern.remove(plane)
                plane.divert()
                self.landing_size -= 1
    
    def generateReport(self):
        print("Report")

    def processArrivals(self):
        print("Arrivals processing")

    def processDepartures(self):
        print("Departures processing")
        
        
    def add_to_landing(self,flight):
        if self.landing_queue == None:
            landing_queue = backend.holding_object(flight,flight.actual_time)
            self.landing_size =1
            return True
        else:
            temp = landing_queue
            while temp.next != None:
                if temp.flight.status >= flight.status:
                    temp  = temp.next
                else:
                    pass#insert into queue here
                    self.landing_size+=1
                    return False
            temp.next = backend.holding_object(flight,flight.actualtime)
            self.landing_size+=1
            return True
