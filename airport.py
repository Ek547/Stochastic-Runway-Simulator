
#placeholder
from enums import *
from backend import holding_object, upcoming_flights
import flight
import runway as r
import datetime

class Airport:
    def __init__(self, inboundRate: int, outboundRate: int, numRunways: int, start_time : datetime.datetime):
        self.inboundFlowRate = inboundRate
        self.outboundFlowRate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holdingPattern = None
        self.takeOffQueue =None
        self.landing_size = 0
        self.take_off_size = 0

        self.store = upcoming_flights(inboundRate,outboundRate,)
        self.current_time = start_time

    def createRunways(self, numRunways: int):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE))
        return runways
    
    # def change_runway_setting(runway number, mode)
    


    
    def addFlight(self, f):
        print("add flight")
    
    def tick(self):
        self.current_time = self.current_time + datetime.timedelta(minutes=1)
        self.processArrivals()
        self.processDepartures()
        #process holding patterns
        for plane in list(self.holdingPattern): 
            plane.consumeFuel()
            if plane.fuel_litres < 10:
                self.holdingPattern.remove(plane)
                plane.divert()
                self.landing_size -= 1
        #process take-ooff queue
        for plane in list(self.takeOffQueue):
            expected_wait = plane.getWaitTime()
            # Cancel if the flight is delayed more than 60 minutes 
            if expected_wait > 60:
                self.takeOffQueue.remove(plane)
                plane.cancel()
                self.take_off_size -= 1
        # allocation phase
        for runway in self.runways:
            if runway.isAvailable():
                
                # if mixed runway mode
                if runway.mode == RunwayMode.MIXED_MODE:
                    land_score = self.calculateLandingScore()
                    take_off_score = self.calculateTakeOffScore()
                    
                    if land_score > take_off_score and len(self.holdingPattern) > 0:
                        priority_flight = self.holdingPattern.pop(0) 
                        runway.assignFlight(priority_flight)
                        self.landing_size -= 1
                    elif len(self.takeOffQueue) > 0:
                        next_departure = self.takeOffQueue.pop(0)
                        runway.assignFlight(next_departure)
                        self.take_off_size -= 1
                        
                # landing only runway mode
                elif runway.mode == RunwayMode.LANDING_ONLY:
                    if len(self.holdingPattern) > 0:
                        priority_flight = self.holdingPattern.pop(0)
                        runway.assignFlight(priority_flight)
                        self.landing_size -= 1
                        
                # take-off only runway mode
                elif runway.mode == RunwayMode.TAKE_OFF_ONLY:
                    if len(self.takeOffQueue) > 0:
                        next_departure = self.takeOffQueue.pop(0)
                        runway.assignFlight(next_departure)
                        self.take_off_size -= 1
    
    def generateReport(self):
        print("Report")

    def processArrivals(self):
        while self.store.check_arrival_time() <= self.current_time:
            new = self.store.get_next_arrival()
            self.add_to_landing(new)
        print("Arrivals processing")

    def processDepartures(self):
        while self.store.check_departure_time() <= self.current_time:
            new = self.store.get_next_departure()
        print("Departures processing")
        




    def add_to_landing(self, flight):
        if self.landing_queue == None:
            landing_queue = holding_object(flight,flight.actual_time)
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

            temp.next = holding_object(flight,flight.actualtime)
            self.landing_size+=1
            return True
    
    def land(self):
        if self.holdingPattern == None:
            return False
        else:
            plane = self.holdingPattern
            self.holdingPattern = self.holdingPattern.next
            self.landing_size -=1
            self.assign_runway(plane)

    def assign_runway(self,flight: holding_object):
        i =0
        while i < len(self.runways) and (self.runways[i].isAvailable() ==False or self.runways[i].getmode() != RunwayMode.TAKE_OFF_ONLY):
           i+=1
        if i<len(self.runways):
           self.runways[i].assignflight(flight.plane)
           print(self.runways[i].number)

        
        
