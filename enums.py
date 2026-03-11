from enum import Enum

class EmergencyStatus(Enum):
     NONE = 1
     LOW_FUEL = 2
     MECHANICAL_FAILURE = 3
     PASSENGER_HEALTH = 4
     
class FlightType(Enum):
     ARRIVAL = 1
     DEPARTURE = 2

class RunwayMode(Enum):
    LANDING_ONLY = "Landing"
    TAKE_OFF_ONLY = "Take Off"
    MIXED_MODE = "Mixed"

class RunwayStatus(Enum):
    AVAILABLE = "Available"
    INSPECTION = "Inspection"
    SNOW_CLEARANCE = "Snow Clearance"
    CLOSED = "Closed"

class AircraftLocation(Enum):
     HOLDING    = "holding"
     LANDING    = "landing"
     LANDED     = "landed"
     TAXIING    = "taxiing"
     TAKEOFF_Q  = "takeoff_queue"
     TAKING_OFF = "taking_off"
     DEPARTED   = "departed"
     DIVERTED   = "diverted"
     CANCELLED   = "cancelled"
     NONE       = "None"
