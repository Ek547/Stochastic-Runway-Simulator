

from enums import RunwayMode, RunwayStatus,AircraftLocation,FlightType
from datetime import datetime, timedelta
import random

class Runway:
    def __init__(self, number: int, length: int, bearing: int, mode: RunwayMode, status: RunwayStatus):
        self.number = number 
        self.length = length 
        self.bearing = bearing #String from 01 - 36 (amount in degrees / 10)
        self.mode = mode #[Landing, Take-Off, Mixed Mode],
        self.status = status #[Available, Runway Inspection, Snow Clearance, Equipment Failure].
        self.allocatedFlight = None #flight object
        self.vacant_time = None #time that the runway will become vacant: uniform between 45-90 seconds
    
    #Returns True if no plane on it
    def isAvailable(self):
        if self.allocatedFlight is None:
            return True
        return False
    
    #Change the runway's mode
    def setMode(self, m: RunwayMode):
        self.mode = m
    
    #Change the runway's status
    def setStatus(self, s):
        self.status = s
    
    #Return the mode
    def getMode(self):
        return self.mode
    
    #Return the status
    def getStatus(self):
        return self.status
    
    #Add a flight to the runway if the runway has no plane on it
    def assignFlight(self, f,t):
        if self.isAvailable():
            self.allocatedFlight = f
            f.use_time = random.uniform(45,90)  #Time that the runway has a plane on it for
            self.vacant_time = t + timedelta(seconds = f.use_time)
            f.location = AircraftLocation.LANDING
            f.assigned_runway = self.number
            return True
        return False

    #Remove the flight from the runway once it has taken off or landed
    def free(self,current_time):
        if self.vacant_time ==None:
            return False
        if current_time >= self.vacant_time:
            if self.allocatedFlight.flight_type == FlightType.ARRIVAL:
                self.allocatedFlight.location = AircraftLocation.LANDED
            else:
                self.allocatedFlight.location = AircraftLocation.DEPARTED
            self.allocatedFlight.assigned_runway =None
            self.allocatedFlight = None #flight object
            self.vacant_time = None #time that the runway will become vacant: uniform between 45-90 seconds
            return True
        return False
    
