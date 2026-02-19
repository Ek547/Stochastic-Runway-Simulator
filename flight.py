import random


#placeholder/template
class Flight:
    def __init__(self, ident, origin, destination, scheduled_time, flight_type):
        self.ident = ident
        self.origin = origin
        self.destination = destination
        self.scheduled_time = scheduled_time
        self.flight_type = flight_type # 'Arrival' or 'Departure'
        self.fuel_litres = random.uniform(20, 60)
        self.status = None
        self.actual_time = None

    def __repr__(self):
            return f"[{self.flight_type}] {self.ident}: {self.origin} -> {self.destination} @ {self.scheduled_time} fuel:{self.fuel_litres}\n"