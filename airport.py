
#placeholder
from enums import *
from backend import upcoming_flights
import flight
import runway as r
import datetime
import os
import stats
import csv
from typing import Callable, Any


class Airport:
    def __init__(self, inboundRate: int, outboundRate: int, numRunways: int, start_time : datetime.datetime):
        self.inboundFlowRate = inboundRate
        self.outboundFlowRate = outboundRate
        self.runways = self.createRunways(numRunways)
        self.holdingPattern = []
        self.takeOffQueue = []
        self.landing_size = 0
        self.take_off_size = 0
        self.stats = stats.Stats()
        #self.current_time = 0         # Added for the clock
        #self.master_schedule = []     # Added for arrival generation
        #self.stats = stats()
        self.store = upcoming_flights(inboundRate,outboundRate,start_time,24)
        self.current_time = start_time

        self.speed_mult = 1.0
        self.sim_time = 0.0
        self._time_accumulator = 0.0

        self.on_aircraft_added:   Callable[[flight.Flight], None] | None = None
        self.on_aircraft_removed: Callable[[flight.Flight], None] | None = None
        self.on_aircraft_state_changed: Callable[[flight.Flight, AircraftLocation], None] | None = None
        self.on_stats_changed:    Callable[[], None] | None = None
        self.on_runway_changed:   Callable[[r.Runway], None] | None = None

    def createRunways(self, numRunways: int):
        runways = []
        for i in range(numRunways): #Need to change this object creation 
            runways.append(r.Runway(i, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE))
        return runways
    
    # Given the index of a runway, change the mode (take-off, landing, mixed)
    def change_runway_mode(self, runway_index, new_mode):
        if 0 <= runway_index < len(self.runways):
            self.runways[runway_index].setMode(new_mode)
            if self.on_runway_changed:
                self.on_runway_changed(self.runways[runway_index])
            print(f"Runway {runway_index} mode changed to {new_mode.name}")
        else:
            print(f"Error: Runway {runway_index} does not exist.")

    #Delete a runway from the airport
    def remove_runway(self):
        if len(self.runways) > 1:
            rwy = self.runways.pop()
            if self.on_runway_changed:
                self.on_runway_changed(rwy)

    #Change the status of a runway
    def set_runway_status(self,num,s):
        if num < len(self.runways):
            self.runways[num].setStatus(s)
    
    #Set the mode of a runway
    def set_runway_mode(self,num,m):
        if num < len(self.runways):
            self.runways[num].setMode(m)

    #Adjusts the hourly inbound flow of planes.   
    def set_inbound_flow_rate(self, new_rate):
        self.inboundFlowRate = new_rate
        self.store = upcoming_flights(self.inboundFlowRate,self.outboundFlowRate,self.current_time,24)
        print(f"Inbound flow rate updated to {self.inboundFlowRate} planes per hour.")
        
    #Adjusts the hourly outbound flow of planes.
    def set_outbound_flow_rate(self, new_rate):
        self.outboundFlowRate = new_rate
        self.store = upcoming_flights(self.inboundFlowRate,self.outboundFlowRate,self.current_time,24)
        print(f"Outbound flow rate updated to {self.outboundFlowRate} planes per hour.")

    #Changes the status of a specific runway (e.g., to simulate snow/failure).
    def change_runway_status(self, runway_index, new_status):
        if 0 <= runway_index < len(self.runways):
            self.runways[runway_index].status = new_status
            if self.on_runway_changed:
                self.on_runway_changed(self.runways[runway_index])
            print(f"Runway {runway_index} status changed to {new_status.name}")
        else:
            print(f"Error: Runway {runway_index} does not exist.")

    #Adds a new runway to the airport up to the maximum limit of 10.
    def add_runway(self):
        if len(self.runways) < 10:
            new_id = len(self.runways)
            new_runway = r.Runway(new_id, 2500, "09", RunwayMode.MIXED_MODE, RunwayStatus.AVAILABLE)
            self.runways.append(new_runway)
            if self.on_runway_changed:
                self.on_runway_changed(new_runway)
            print(f"Runway {new_id} added to the airport. Total runways: {len(self.runways)}")
        else:
            print("Error: Maximum capacity of 10 runways reached.")

    #Generate a new emergency, and add it to the holding pattern
    def spawn_emergency(self):
        new = self.store.get_next_arrival()
        new.status = EmergencyStatus.PASSENGER_HEALTH
        new.location = AircraftLocation.HOLDING
        self.holdingPattern.append(new)
        self.stats.planes_in_system +=1
        self.landing_size += 1
        self.holdingPattern.sort(key=lambda p: (
            not p.isEmergency(), 
            round(p.fuel_litres / 5) * 5,
            p.scheduled_time
            ))
    
    def addFlight(self, f):
        print("add flight")
    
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
        self.free_runways()
        self.processArrivals()
        self.processDepartures()
        
        # Populate UI stats values
        self.stats.numHolding = len(self.holdingPattern)
        self.stats.numTakeoff = len(self.takeOffQueue)
        self.stats.landingQueueLength(self.landing_size)
        self.stats.takeoffQueueLength(self.take_off_size)
        
        # process holding patterns
        alt = 1000
        for plane in list(self.holdingPattern): 
            plane.consumeFuel()
            plane.altitude = alt
            alt += 1000
            if plane.fuel_litres < 10:
                self.holdingPattern.remove(plane)
                plane.divert()
                self.stats.divert()
                self.landing_size -= 1
                if self.on_aircraft_removed:
                    self.on_aircraft_removed(plane)
                    
        # process take-off queue
        for plane in list(self.takeOffQueue):
            expected_wait = plane.getWaitTime(self.current_time)
            # Cancel if the flight is delayed more than 60 minutes 
            if expected_wait > 60:
                self.takeOffQueue.remove(plane)
                plane.cancel()
                self.stats.cancel()
                self.take_off_size -= 1
                if self.on_aircraft_removed:
                    self.on_aircraft_removed(plane)
                    
        # allocation phase
        for runway in self.runways:
            if runway.isAvailable() and runway.status == RunwayStatus.AVAILABLE:
                if runway.mode == RunwayMode.MIXED_MODE:
                    land_score = self.calculateLandingScore()
                    take_off_score = self.calculateTakeOffScore()
                    if land_score > take_off_score and len(self.holdingPattern) > 0:
                        self._assign_landing(runway)
                    elif len(self.takeOffQueue) > 0:
                        self._assign_takeoff(runway)
                        
                elif runway.mode == RunwayMode.LANDING_ONLY:
                    if len(self.holdingPattern) > 0: 
                        self._assign_landing(runway)
                        
                elif runway.mode == RunwayMode.TAKE_OFF_ONLY:
                    if len(self.takeOffQueue) > 0:
                        self._assign_takeoff(runway)
                        
        if self.on_stats_changed:
            self.on_stats_changed()
    
    #Land the next plane on a given runway
    def _assign_landing(self, runway):
        priority_flight = self.holdingPattern.pop(0) 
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
        next_departure = self.takeOffQueue.pop(0)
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
        f.write(f"Inbound Flow Rate: {self.inboundFlowRate} \n")
        f.write(f"Outbound Flow Rate: {self.outboundFlowRate} \n")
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
    
    #Generate a csv file for the current statistics
    def generateCompareReport(self):
        if not os.path.exists("myReport.csv"):
            f = open("myReport.csv", "w", newline='')
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            list1 = ["Inbound Flow Rate", "Outbound Flow Rate", "Number of Runways", "Maximum size of Take-off queue", "Average departure wait time", "Maximum delay for departures","Average delay for departures", "Maximum Size of Holding Pattern","Average hold time", "Maximum delay for arrivals","Average delay for arrivals", "Number of landing runways","Number of take-off runways","Number of mixed-mode runways", "Maximum number of cancelled planes","Maximum number of diverted planes"]
            w.writerow(list1)
            f.close()
            print(f"The new csv report has been saved to {os.getcwd()}")
        self.addCompareReport() 
    
    #Update a previously created csv file with the current statistics
    def addCompareReport(self):
        f = open("myReport.csv", "a", newline='')
        landing, takeoff, mixed = self.getRunwayInfo()
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        list1 = [self.inboundFlowRate, self.outboundFlowRate, len(self.runways), self.stats.maxTakeOff, self.stats.calcAvgWaitTakeoff(), self.stats.maxDelayTakeoff, self.stats.calcAvgDelayTakeoff(), self.stats.maxLanding, self.stats.calcAvgWaitLanding(), self.stats.maxDelayLanding, self.stats.calcAvgDelayLanding(), landing, takeoff, mixed, self.stats.cancelled, self.stats.diverted]
        w.writerow(list1)
        f.close()

    # def processArrivals(self):
    #         new_arrivals = False
    #         # Look through the schedule for flights arriving right now
    #         for flight in self.master_schedule:
    #             if flight.flight_type == flight.FlightType.ARRIVAL and flight.actual_time == self.current_time:
    #                 self.holdingPattern.append(flight)
    #                 self.landing_size += 1
    #                 new_arrivals = True
    #                 print(f"[{self.current_time}] Flight {flight.ident} has entered the holding pattern!")
    
    #         # Re-sort holding pattern: 1. Emergencies, 2. Fuel Critical, 3. FIFO
    #         if new_arrivals:
    #             self.holdingPattern.sort(key=lambda p: (
    #                 not p.isEmergency(), 
    #                 p.fuel_litres >= 10, 
    #                 p.scheduled_time
    #             ))

    #Add new arrivals to the airport
    def processArrivals(self):
        new_arrival =False
        while self.store.check_arrival_time() != None and self.store.check_arrival_time() <= self.current_time:
            new = self.store.get_next_arrival()
            new.location = AircraftLocation.HOLDING
            self.holdingPattern.append(new)
            #print("New arrival:", new)
            new_arrival = True
            self.stats.planes_in_system +=1
            self.landing_size += 1
        if new_arrival:
            self.holdingPattern.sort(key=lambda p: (
                not p.isEmergency(), 
                round(p.fuel_litres / 5) * 5,
                p.scheduled_time
                 ))            # Resort the holding pattern to include the new arrival
        #print("Arrivals processing")

    #Add new departures to the airport
    def processDepartures(self):
        while self.store.check_departure_time() != None and self.store.check_departure_time() <= self.current_time:
            new = self.store.get_next_departure()
            new.location = AircraftLocation.TAKEOFF_Q
            self.takeOffQueue.append(new)
            #print("New departure:", new)
            self.take_off_size += 1
            self.stats.planes_in_system +=1

        #print("Departures processing")

    
    #Calculate the landing score for mixed mode - Formula: Total Expected Delay + Weighted Inverse of Fuel Left   
    def calculateLandingScore(self):
        total_score = 0
        for plane in self.holdingPattern:
            delay = plane.getWaitTime(self.current_time)
            if delay is not None:
                total_score += delay
            if plane.fuel_litres > 0:
                total_score += (10.0 / plane.fuel_litres) # Fuel Penalty
            if plane.status != EmergencyStatus.NONE:   #Prioritise landing emergencies
                total_score += 10000
        return total_score

    
    #Calculate the take-off score for mixed mode - Formula: Total Expected Delay of Queue       
    def calculateTakeOffScore(self):
        total_score = 0
        for plane in self.takeOffQueue:
            delay = plane.getWaitTime(self.current_time)
            if delay is not None:
                total_score += delay
        return total_score

    
    # def land(self):
    #     if self.holdingPattern == None:
    #         return False
    #     else:
    #         plane = self.holdingPattern
    #         self.holdingPattern = self.holdingPattern.next
    #         self.landing_size -=1
    #         self.assign_runway(plane)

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

    #Remove a flight from a runway after it has landed/taken off
    def free_runways(self):
        for i in range(len(self.runways)):
            # Keep a reference to the flight before it is freed
            completed_flight = self.runways[i].allocatedFlight
            
            if self.runways[i].free(self.current_time):
                self.stats.planes_in_system -= 1
                
                # Remove the aircraft from the UI
                if self.on_aircraft_removed and completed_flight:
                    self.on_aircraft_removed(completed_flight)

#Generate a new report if one already exists
def createFile():
    i = 1
    str = "report.txt"
    while os.path.exists(str):
        str = "report" + f"{i}" + ".txt"
        i += 1
    return str

