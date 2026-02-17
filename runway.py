from enum import Enum
#Tempate/placeholder
class Runway:
    def __init__(self,number, length, bearing, mode,status):
        self.number = number
        self.length = length
        self.bearing = bearing
        self.mode = mode #[Landing, Take-Off, Mixed Mode],
        self.status = status #[Available, Runway Inspection, Snow Clearance, Equipment Failure].
        self.allocatedFlight = None
    
    def isAvailable(self):
        if self.allocatedFlight is None:
            return True
        return False
    
    def setMode(self, m):
        self.mode = m
    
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
