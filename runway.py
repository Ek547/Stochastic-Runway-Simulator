

from enums import RunwayMode, RunwayStatus,AircraftLocation
from datetime import datetime
import random

#Tempate/placeholder
class Runway:
    def __init__(self, number: int, length: int, bearing: int, mode: RunwayMode, status: RunwayStatus):
        self.number = number 
        self.length = length #Currently setting all lengths to 2,500m - change this if time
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
    
    #Change the runways mode
    def setMode(self, m: RunwayMode):
        self.mode = m
    
    def setStatus(self, s):
        self.status = s
    
    def getMode(self):
        return self.mode
    
    def getStatus(self):
        return self.status
    
    #Add a flight to the runway if the runway has no plane on it
    def assignFlight(self, f,t):
        if self.isAvailable():
            self.allocatedFlight = f
            self.vacant_time = t + datetime.timedelta(seconds = random.uniform(45,90))
            f.location = AircraftLocation.LANDING
            return True
        return False
    
    def free(self,current_time):
        if current_time >= self.vacant_time:
            self.allocatedFlight.location = AircraftLocation.LANDED
            self.vacant_time = t + datetime.timedelta(seconds = random.uniform(45,90))
            return True
        return False
    
    def free(self,current_time):
        if current_time >= self.vacant_time:
            self.allocatedFlight = None
            self.vacant_time = None
            return True
        return False
