
import random
import string
from dataclasses import dataclass, field
from enum import Enum


                                                                                 

class AircraftState(Enum):
    HOLDING    = "holding"
    LANDING    = "landing"
    LANDED     = "landed"
    TAXIING    = "taxiing"
    TAKEOFF_Q  = "takeoff_queue"
    TAKING_OFF = "taking_off"
    DEPARTED   = "departed"
    DIVERTED   = "diverted"
    EMERGENCY  = "emergency"

class RunwayMode(Enum):
    MIXED    = "Mixed"
    LANDING  = "Landing"
    TAKEOFF  = "Take Off"
    CLOSED   = "Closed"

class RunwayStatus(Enum):
    AVAILABLE          = "Available"
    RUNWAY_INSPECTION  = "Runway Inspection"
    SNOW_CLEARANCE     = "Snow Clearance"
    EQUIPMENT_FAILURE  = "Equipment Failure"

ORIGINS = [
    "LHR", "JFK", "CDG", "AMS", "FRA", "MAD", "BCN",
    "FCO", "DXB", "SIN", "HKG", "NRT", "LAX", "ORD",
    "ATL", "DFW", "MUC", "ZRH", "CPH", "OSL",
]

AIRCRAFT_TYPES = ["A320", "B737", "A380", "B777", "A350", "B787", "A321", "B757"]


                                                                                 

@dataclass
class Aircraft:
    callsign: str
    origin: str
    destination: str
    aircraft_type: str
    state: AircraftState = AircraftState.HOLDING

                 
    altitude: float = 8000.0                
    ground_speed: float = 0.0              
    fuel_remaining: float = 100.0            
    is_emergency: bool = False

                                       
    scheduled_arrival: int = 0
    actual_arrival: int = -1

                    
    total_delay: float = 0.0                 

                                                                 
    canvas_x: float = 0.0
    canvas_y: float = 0.0
    canvas_id: int = -1                                     
    label_id: int = -1

                    
    state_timer: float = 0.0                                        
    assigned_runway: str = ""

    @staticmethod
    def generate(sim_time: int) -> "Aircraft":
        orig = random.choice(ORIGINS)
        dest = random.choice([o for o in ORIGINS if o != orig])
        letters = random.choices(string.ascii_uppercase, k=2)
        digits  = random.choices(string.digits, k=3)
        callsign = "".join(letters) + "".join(digits)
        return Aircraft(
            callsign=callsign,
            origin=orig,
            destination=dest,
            aircraft_type=random.choice(AIRCRAFT_TYPES),
            altitude=round(random.uniform(3000, 10000), 0),
            ground_speed=round(random.uniform(180, 280), 0),
            fuel_remaining=round(random.uniform(30, 95), 1),
            is_emergency=False,
            scheduled_arrival=sim_time,
        )

    @property
    def colour(self) -> str:
        """Return hex colour based on state/emergency."""
        if self.is_emergency:
            return "#DC2626"
        match self.state:
            case AircraftState.HOLDING:
                return "#2563EB"
            case AircraftState.LANDING | AircraftState.LANDED | AircraftState.TAXIING:
                return "#2563EB"
            case AircraftState.TAKEOFF_Q:
                return "#CA8A04"
            case AircraftState.TAKING_OFF:
                return "#059669"
            case _:
                return "#94A3B8"


                                                                                 

@dataclass
class Runway:
    name: str
    mode: RunwayMode = RunwayMode.MIXED
    status: RunwayStatus = RunwayStatus.AVAILABLE
    occupied_by: str = ""                                          
    occupancy_timer: float = 0.0                                   

    @property
    def is_available(self) -> bool:
        return (
            self.status == RunwayStatus.AVAILABLE
            and self.mode != RunwayMode.CLOSED
            and self.occupied_by == ""
        )

    @property
    def accepts_landing(self) -> bool:
        return self.is_available and self.mode in (RunwayMode.MIXED, RunwayMode.LANDING)

    @property
    def accepts_takeoff(self) -> bool:
        return self.is_available and self.mode in (RunwayMode.MIXED, RunwayMode.TAKEOFF)
