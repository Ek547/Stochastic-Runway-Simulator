import random
from enum import Enum


#placeholder/template
class Flight:
    def __init__(self, ident, origin, destination, scheduled_time, flight_type):
        self.ident = ident
        self.origin = origin
        self.destination = destination
        self.scheduled_time = scheduled_time
        self.flight_type = flight_type # 'Arrival' or 'Departure'
        self.fuel_litres = random.uniform(20, 60)
        self.actual_time = None#Normal distribution generaton here,guneet
        self.status = EmergencyStatus.NONE

    def __repr__(self):
            return f"[{self.flight_type}] {self.ident}: {self.origin} -> {self.destination} @ {self.scheduled_time} fuel:{self.fuel_litres}\n"
    
    def getWaitTime(self):
         print("wait time")

    def consumeFuel(self):
         print("Reduce fuel")
    
    def isEmergency(self):
         if self.status == EmergencyStatus.NONE:
              return False
         return True
    
class EmergencyStatus(Enum):
     NONE = 1
     LOW_FUEL = 2
     MECHANICAL_FAILURE = 3
     PASSENGER_HEALTH = 4

class FlightType(Enum):
     ARRIVAL = 1
     DEPARTURE = 2