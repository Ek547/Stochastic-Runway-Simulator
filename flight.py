from numpy import random
import datetime

from enums import EmergencyStatus, FlightType, AircraftLocation

class Flight:
   def __init__(self, ident: str, origin: str, destination: str, scheduled_time:datetime.datetime, flight_type: FlightType):
      self.ident = ident
      self.origin = origin
      self.destination = destination
      self.scheduled_time = scheduled_time
      self.flight_type = flight_type # 'Arrival' or 'Departure'
      self.fuel_litres = random.uniform(20, 60)
      self.altitude = 10000
      self.ground_speed = flight_type.value%2 *100
      self.actual_time = getRandomTime(scheduled_time)
      self.status = EmergencyStatus.NONE
      self.estimated_Arrival_time = scheduled_time
      self.location = AircraftLocation.NONE
      self.assigned_runway = None
      self.use_time = 1
      self.state_timer = 0

   #Return a print representation of the flight
   def __repr__(self):
      return f"[{self.flight_type}] {self.ident}: {self.origin} -> {self.destination} @ {self.scheduled_time} fuel:{self.fuel_litres}\n"
      
   #Calculates how long the plane has been waiting in minutes.
   def getWaitTime(self, current_time: datetime.datetime):
      if self.actual_time is not None:
         # Calculate the difference between now and when the plane was generated
         delay = current_time - self.actual_time     
         # Convert the datetime difference into total minutes
         if delay.total_seconds() > 0:
            return delay.total_seconds() / 60.0
      return 0

   #Reduce the amount of fuel left for the flight
   def consumeFuel(self):
      self.fuel_litres -= 1

   #Returns true if the status of plane isn't None, otherwise returns False
   def isEmergency(self):
      if self.status == EmergencyStatus.NONE:
            return False
      return True

   #Cancel a plane by changing its location
   def cancel(self):
      self.location = AircraftLocation.CANCELLED

   #Divert a plane by changing its location
   def divert(self):
      self.location = AircraftLocation.DIVERTED

   #Generate a time from a normal distribution
   def getRandomTime(time: datetime.datetime):
      displacement = random.normal(0, 5)
      timeDiff = datetime.timedelta(minutes=displacement)
      return time+timeDiff
