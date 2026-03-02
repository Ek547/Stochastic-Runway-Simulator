from numpy import random
import datetime

from enums import EmergencyStatus, FlightType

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
    
<<<<<<< HEAD
    def divert(self):
         self.flight_type = FlightType.DIVERTED

    def cancel(self):
         self.flight_type = FlightType.CANCELLED
    
class EmergencyStatus(Enum):
     NONE = 1
     LOW_FUEL = 2
     MECHANICAL_FAILURE = 3
     PASSENGER_HEALTH = 4
=======
def getRandomTime(time: datetime.datetime):
     displacement = random.normal(0, 5)
     timeDiff = datetime.timedelta(minutes=displacement)
     return time+timeDiff
>>>>>>> 41e2fded3bf3e68b5e4ae0fc0a5f9d99c99f8024

<<<<<<< HEAD
class FlightType(Enum):
     ARRIVAL = 1
     DEPARTURE = 2
     CANCELLED = 3
     DIVERTED = 4
=======
>>>>>>> 41e2fded3bf3e68b5e4ae0fc0a5f9d99c99f8024