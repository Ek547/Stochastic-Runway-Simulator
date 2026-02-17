from enum import Enum
#Tempate/placeholder
class Runway:
    def __init__(self,number, length, bearing, mode,status):
        self.number = number 
        self.length = length #Currently setting all lengths to 2,500m - change this if time
        self.bearing = bearing #String from 01 - 36 (amount in degrees / 10)
        self.mode = mode #[Landing, Take-Off, Mixed Mode],
        self.status = status #[Available, Runway Inspection, Snow Clearance, Equipment Failure].
        self.allocatedFlight = None
    
    #Returns True if no plane on it
    def isAvailable(self):
        if self.allocatedFlight is None:
            return True
        return False
    
    #Change the runways mode
    def setMode(self, m):
        self.mode = m
    
    #Add a flight to the runway if the runway has no plane on it
    def assignFlight(self, f):
        if self.isAvailable():
            self.allocatedFlight = f
            return True
        return False
    

class RunwayMode(Enum):
    LANDING_ONLY = 1
    TAKE_OFF_ONLY = 2
    MIXED_MODE = 3

class RunwayStatus(Enum):
    AVAILABLE = 1
    INSPECTION = 2
    SNOW_CLEARANCE = 3
    CLOSED = 4

