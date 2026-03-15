
#placeholder
from enums import *
from backend import holding_object, upcoming_flights,stats
import flight
import runway as r
import datetime
import os
import stats
import csv

class Airport:
    def __init__(self, inboundRate: int, outboundRate: int, numRunways: int, start_time : datetime.datetime):
        #initalizes the object with most of the variables being set here
        self.inbound_flow_rate = inboundRate
        self.outbound_flow_rate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holding_pattern = []
        self.take_off_queue = []
        self.landing_size = 0
        self.take_off_size = 0
        self.stats = stats.Stats()
        self.store = upcoming_flights(inboundRate,outboundRate,start_time,24)
        self.current_time = start_time

    def createRunways(self, numRunways: int):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE))
        return runways
    
    # def change_runway_setting(runway number, mode)
    def change_runway_mode(self, runway_index, new_mode):

        if 0 <= runway_index < len(self.runways):
            self.runways[runway_index].setMode(new_mode)
            print(f"Runway {runway_index} mode changed to {new_mode.name}")
        else:
            print(f"Error: Runway {runway_index} does not exist.")
            
    #Adjusts the hourly inbound flow of planes.   
    def set_inbound_flow_rate(self, new_rate):
        self.inbound_flow_rate = new_rate
        self.store = upcoming_flights(self.inbound_flow_rate,self.outbound_flow_rate,self.current_time,24)
        print(f"Inbound flow rate updated to {self.inbound_flow_rate} planes per hour.")
        
    #Adjusts the hourly outbound flow of planes.
    def set_outbound_flow_rate(self, new_rate):
        self.outbound_flow_rate = new_rate
        self.store = upcoming_flights(self.inbound_flow_rate,self.outbound_flow_rate,self.current_time,24)
        print(f"Outbound flow rate updated to {self.outbound_flow_rate} planes per hour.")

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

    #Generate a new emergency, and add it to the holding pattern
    def spawn_emergency(self):
        new = self.store.get_next_arrival()
        new.status = EmergencyStatus.PASSENGER_HEALTH
        new.location = AircraftLocation.HOLDING
        self.holding_pattern.append(new)
        self.stats.planes_in_system +=1
        self.landing_size += 1
        self.holding_pattern.sort(key=lambda p: (
            not p.isEmergency(), 
            round(p.fuel_litres / 5) * 5,
            p.scheduled_time
            ))
    
    #Tick function, run every minute to simulate airport operations
    def tick(self, dt=None):
        if dt is not None:
            # 1 real second represents 60 simulation seconds at standard speed
            sim_seconds = dt * self.speed_mult * 60.0
            self._time_accumulator += sim_seconds
            self.sim_time += sim_seconds

            # Advance animation timers on the runways
            for rwy in self.runways:
                if rwy.allocatedFlight:
                    ac = rwy.allocatedFlight
                    if not hasattr(ac, 'state_timer'):
                        ac.state_timer = 0.0
                    ac.state_timer += dt * self.speed_mult

            # Trigger minute updates if enough time has built up
            while self._time_accumulator >= 60.0:
                self._time_accumulator -= 60.0
                self._tick_one_minute()
        else:
            # Handles fixed steps when dt is not provided
            self.sim_time += 60.0
            self._tick_one_minute()

    #Processes arrivals and departures every minute of simulation time       
    def _tick_one_minute(self):
        self.current_time = self.current_time + datetime.timedelta(minutes=1)
        self.free_runways()#free all empty runways
        self.processArrivals()
        self.processDepartures()
        
        # Populate UI stats values
        self.stats.numHolding = len(self.holding_pattern)
        self.stats.numTakeoff = len(self.take_off_queue)
        self.stats.landingQueueLength(self.landing_size)
        self.stats.take_off_queueLength(self.take_off_size)
        
        # process holding patterns
        alt = 1000
        for plane in list(self.holding_pattern): 
            plane.consumeFuel()
            if plane.fuel_litres < 10:
                self.holding_pattern.remove(plane)
                plane.divert()
                self.stats.divert()
                self.landing_size -= 1
                if self.on_aircraft_removed:
                    self.on_aircraft_removed(plane)
                    
        # process take-off queue
        for plane in list(self.take_off_queue):
            expected_wait = plane.getWaitTime(self.current_time)
            # Cancel if the flight is delayed more than 60 minutes 
            if expected_wait > 60:
                self.take_off_queue.remove(plane)
                plane.cancel()
                self.stats.cancel()
                self.take_off_size -= 1
        # allocation phase
        for runway in self.runways:
            if runway.isAvailable() and runway.status == RunwayStatus.AVAILABLE:
                #mixed mode case: calculate scores and assign runway to the higher priority queue
                if runway.mode == RunwayMode.MIXED_MODE:
                    land_score = self.calculateLandingScore()
                    take_off_score = self.calculateTakeOffScore()
                    if land_score > take_off_score and len(self.holding_pattern) > 0:
                        self._assign_landing(runway)
                    elif len(self.take_off_queue) > 0:
                        self._assign_takeoff(runway)
                
                #landing and take off only cases are just assigned if there are planes in the respective queues
                elif runway.mode == RunwayMode.LANDING_ONLY:
                    if len(self.holding_pattern) > 0: 
                        self._assign_landing(runway)
                        
                # take-off only runway mode
                elif runway.mode == RunwayMode.TAKE_OFF_ONLY:
                    if len(self.take_off_queue) > 0:
                        self._assign_takeoff(runway)
                        
        if self.on_stats_changed:
            self.on_stats_changed()
    
    #Land the next plane on a given runway
    def _assign_landing(self, runway):
        priority_flight = self.holding_pattern.pop(0) 
        print(priority_flight)
        
        if runway.assignFlight(priority_flight, self.current_time):
            priority_flight.state = priority_flight.location # Mirrors state for UI
            priority_flight.assigned_runway = runway.number
            priority_flight.state_timer = 0.0
            
            self.stats.landing(priority_flight, self.current_time)  #Update airport statistics
            self.landing_size -= 1
            
            if self.on_aircraft_state_changed:
                self.on_aircraft_state_changed(priority_flight, AircraftLocation.HOLDING)

    #Takeoff the next plane from a given runway
    def _assign_takeoff(self, runway):
        next_departure = self.take_off_queue.pop(0)
        print(next_departure)
        
        if runway.assignFlight(next_departure, self.current_time):
            # The runway class sets the location to LANDING by default. We need to correct it.
            next_departure.location = AircraftLocation.TAKING_OFF 
            next_departure.state = next_departure.location  # Mirrors state for UI
            next_departure.assigned_runway = runway.number
            next_departure.state_timer = 0.0
            
            self.stats.takeoff(next_departure, self.current_time)  #Update airport statistics
            self.take_off_size -= 1
            
            if self.on_aircraft_state_changed:
                self.on_aircraft_state_changed(next_departure, AircraftLocation.TAKEOFF_Q)


    #Generate a txt file using the current airport statistics
    def generateReport(self):
        f = open(createFile(), "w")
        f.write("Report:\n")
        f.write(f"Inbound Flow Rate: {self.inbound_flow_rate} \n")
        f.write(f"Outbound Flow Rate: {self.outbound_flow_rate} \n")
        f.write(f"Number of runways: {len(self.runways)} \n")
        f.write("\n")
        f.write(f"Maximum Size of Take-off queue: {self.stats.maxTakeOff}\n")
        f.write(f"Average wait time to depart: {self.stats.calcAvgWaitTakeoff()}\n")
        f.write(f"Maximum delay for departures: {self.stats.maxDelayTakeoff}\n")
        f.write(f"Average delay for departures: {self.stats.calcAvgDelayTakeoff()}\n")
        f.write("\n")
        f.write(f"Maximum Size of Holding Pattern: {self.stats.maxLanding}\n")
        f.write(f"Average hold time: {self.stats.calcAvgWaitLanding()}\n")
        f.write(f"Maximum delay for arrivals: {self.stats.maxDelayLanding}\n")
        f.write(f"Average delay for arrivals: {self.stats.calcAvgDelayLanding()}\n")
        f.write("\n")
        landing, takeoff, mixed = self.getRunwayInfo()
        f.write(f"Number of landing runways: {landing} \n")
        f.write(f"Number of take-off runways: {takeoff} \n")
        f.write(f"Number of mixed-mode runways: {mixed} \n")
        f.write("\n")
        f.write(f"Maximum number of cancelled planes: {self.stats.cancelled}\n")
        f.write(f"Maximum number of diverted planes: {self.stats.diverted}\n")
        f.close()
        print(f"The new report has been saved to {os.getcwd()}")
    
    def generateCompareReport(self):
        if not os.path.exists("myReport.csv"):
            f = open("myReport.csv", "w", newline='')
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            list1 = ["Inbound Flow Rate", "Outbound Flow Rate", "Number of Runways", "Maximum size of Take-off queue", "Average departure wait time", "Maximum delay for departures","Average delay for departures", "Maximum Size of Holding Pattern","Average hold time", "Maximum delay for arrivals","Average delay for arrivals", "Number of landing runways","Number of take-off runways","Number of mixed-mode runways", "Maximum number of cancelled planes","Maximum number of diverted planes"]
            w.writerow(list1)
            f.close()
        self.addCompareReport() 
    
    def addCompareReport(self):
        f = open("myReport.csv", "a", newline='')
        landing, takeoff, mixed = self.getRunwayInfo()
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        list1 = [self.inbound_flow_rate, self.outbound_flow_rate, len(self.runways), self.stats.maxTakeOff, self.stats.calcAvgWaitTakeoff(), self.stats.maxDelayTakeoff, self.stats.calcAvgDelayTakeoff(), self.stats.maxLanding, self.stats.calcAvgWaitLanding(), self.stats.maxDelayLanding, self.stats.calcAvgDelayLanding(), landing, takeoff, mixed, self.stats.cancelled, self.stats.diverted]
        w.writerow(list1)
        f.close()

    #Add new arrivals to the airport
    def processArrivals(self):
        new_arrival =False
        while self.store.check_arrival_time() != None and self.store.check_arrival_time() <= self.current_time:
            new = self.store.get_next_arrival()
            new.location = AircraftLocation.HOLDING
            self.holding_pattern.append(new)
            #print("New arrival:", new)
            new_arrival = True
            self.landing_size += 1
        if new_arrival:
            self.holding_pattern.sort(key=lambda p: (
                not p.isEmergency(), 
                round(p.fuel_litres / 5) * 5,
                p.scheduled_time
                 ))            # Resort the holding pattern to include the new arrival

    def processDepartures(self):
        while self.store.check_departure_time() != None and self.store.check_departure_time() <= self.current_time:
            new = self.store.get_next_departure()
            new.location = AircraftLocation.TAKEOFF_Q
            self.take_off_queue.append(new)
            #print("New departure:", new)
            self.take_off_size += 1
        print("Departures processing")

    
    # Formula: Total Expected Delay + Weighted Inverse of Fuel Left   
    def calculateLandingScore(self):
        total_score = 0
        for plane in self.holding_pattern:
            delay = plane.getWaitTime(self.current_time)
            if delay is not None:
                total_score += delay
            if plane.fuel_litres > 0:
                total_score += (10.0 / plane.fuel_litres) # Fuel Penalty
        return total_score

    
    # Formula: Total Expected Delay of Queue       
    def calculateTakeOffScore(self):
        total_score = 0
        for plane in self.take_off_queue:
            delay = plane.getWaitTime(self.current_time)
            if delay is not None:
                total_score += delay
        return total_score

    #Calculate statistics for the final report
    def getRunwayInfo(self):
        landing = 0
        takeoff = 0
        mixed = 0
        for i in self.runways:
            if i.mode == RunwayMode.LANDING_ONLY:
                landing += 1
            elif i.mode == RunwayMode.TAKE_OFF_ONLY:
                takeoff += 1
            else:
                mixed += 1
        return landing, takeoff, mixed

    def free_runways(self):
        for i in range(len(self.runways)):
            self.runways[i].free(self.current_time)



def createFile():
    i = 1
    str = "report.txt"
    while os.path.exists(str):
        str = "report" + f"{i}" + ".txt"
        i += 1
    return str

