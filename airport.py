
#placeholder
from enums import *
import backend
import flight
import runway as r

class Airport:
    def __init__(self, inboundRate: int, outboundRate: int, numRunways: int):
        self.inboundFlowRate = inboundRate
        self.outboundFlowRate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holdingPattern = []
        self.takeOffQueue = []
        self.landing_size = 0
        self.take_off_size = 0
        self.current_time = 0         # Added for the clock
        self.master_schedule = []     # Added for arrival generation

    def createRunways(self, numRunways: int):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE))
        return runways
    
    # def change_runway_setting(runway number, mode)
        """
        Changes the operating mode of a specific runway, Modes: LANDING_ONLY, TAKE_OFF_ONLY, MIXED_MODE
        """
    def change_runway_mode(self, runway_index, new_mode):

        if 0 <= runway_index < len(self.runways):
            self.runways[runway_index].setMode(new_mode)
            print(f"Runway {runway_index} mode changed to {new_mode.name}")
        else:
            print(f"Error: Runway {runway_index} does not exist.")
            
    def set_inbound_flow_rate(self, new_rate):
        """Adjusts the hourly inbound flow of planes."""
        self.inboundFlowRate = new_rate
        print(f"Inbound flow rate updated to {self.inboundFlowRate} planes per hour.")

    def set_outbound_flow_rate(self, new_rate):
        """Adjusts the hourly outbound flow of planes."""
        self.outboundFlowRate = new_rate
        print(f"Outbound flow rate updated to {self.outboundFlowRate} planes per hour.")

    #Changes the status of a specific runway (e.g., to simulate snow/failure).
    def change_runway_status(self, runway_index, new_status):
        if 0 <= runway_index < len(self.runways):
            self.runways[runway_index].status = new_status
            print(f"Runway {runway_index} status changed to {new_status.name}")
        else:
            print(f"Error: Runway {runway_index} does not exist.")

    #Adds a new runway to the airport up to the maximum limit of 10.
    def add_runway(self):
        if len(self.runways) < 10:
            new_id = len(self.runways)
            new_runway = r.Runway(new_id, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE)
            self.runways.append(new_runway)
            print(f"Runway {new_id} added to the airport. Total runways: {len(self.runways)}")
        else:
            print("Error: Maximum capacity of 10 runways reached.")

    
    def addFlight(self, f):
        print("add flight")
    
    def tick(self):
        self.current_time += 1 # Advance the internal clock
        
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
    
    #Checks schedule for arriving flights, adds to holding pattern, and sorts by priority.
    def processArrivals(self):
            new_arrivals = False
            # Look through the schedule for flights arriving right now
            for flight in self.master_schedule:
                if flight.flight_type == flight.FlightType.ARRIVAL and flight.actual_time == self.current_time:
                    self.holdingPattern.append(flight)
                    self.landing_size += 1
                    new_arrivals = True
                    print(f"[{self.current_time}] Flight {flight.ident} has entered the holding pattern!")
    
            # Re-sort holding pattern: 1. Emergencies, 2. Fuel Critical, 3. FIFO
            if new_arrivals:
                self.holdingPattern.sort(key=lambda p: (
                    not p.isEmergency(), 
                    p.fuel_litres >= 10, 
                    p.scheduled_time
                ))


    def processDepartures(self):
        print("Departures processing")
        
    def calculateLandingScore(self):
        return 0

    def calculateTakeOffScore(self):
        return 0




    def add_to_landing(self, flight):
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
    
    def land(self):
        if self.holdingPattern == None:
            return False
        else:
            plane = self.holdingPattern
            self.holdingPattern = self.holdingPattern.next
            self.landing_size -=1
            self.assign_runway(plane)

    def assign_runway(self,flight: backend.holding_object):
        i =0
        while i < len(self.runways) and (self.runways[i].isAvailable() ==False or self.runways[i].getmode() != RunwayMode.TAKE_OFF_ONLY):
           i+=1
        if i<len:
           self.runways[i].assignflight(flight.plane)
           print(self.runways[i].number)

        
        
