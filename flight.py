from numpy import random
import datetime

from enums import EmergencyStatus, FlightType, AircraftLocation

#placeholder/template
class Flight:
    # Can't do type hints for out custom classes, like flightype due to code ordering. Might be worth using an enums.py
    def __init__(self, ident: str, origin: str, destination: str, scheduled_time:datetime.datetime, flight_type: FlightType):
        self.ident = ident
        self.origin = origin
        self.destination = destination
        self.scheduled_time = scheduled_time
        self.flight_type = flight_type # 'Arrival' or 'Departure'
        self.fuel_litres = random.uniform(20, 60)
        self.actual_time = getRandomTime(scheduled_time)
        self.status = EmergencyStatus.NONE
        self.estimated_Arrival_time = scheduled_time
        self.location = AircraftLocation.NONE


        
    def __repr__(self):
        return f"[{self.flight_type}] {self.ident}: {self.origin} -> {self.destination} @ {self.scheduled_time} fuel:{self.fuel_litres}\n"
    
    def getWaitTime(self):
        print("wait time")

    def consumeFuel(self):
        self.fuel_litres -= 1
    
    def isEmergency(self):
         if self.status == EmergencyStatus.NONE:
              return False
         return True
    
def getRandomTime(time: datetime.datetime):
     displacement = random.normal(0, 5)
     timeDiff = datetime.timedelta(minutes=displacement)
     return time+timeDiff
