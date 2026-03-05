from enums import RunwayMode, RunwayStatus

#Tempate/placeholder
class Runway:
    def __init__(self, number: int, length: int, bearing: int, mode: RunwayMode, status: RunwayStatus):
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
    def setMode(self, m: RunwayMode):
        self.mode = m
    
    def setStatus(self. s):
        self.status = s
    
    def getMode(self):
        return self.mode
    
    def getStatus(self):
        return self.status
    
    #Add a flight to the runway if the runway has no plane on it
    def assignFlight(self, f):
        if self.isAvailable():
            self.allocatedFlight = f
            return True
        return False
