from datetime import datetime, timedelta
import random
import flight
from enums import FlightType, EmergencyStatus


class upcoming_flights:
    def __init__(self,inbound,outbound,start,num_hours):
        self.arrivals = []
        self.departures = []
        self.generate_flights(inbound,outbound,start,num_hours)
        self.arrivals.sort(key=lambda flight: flight.actual_time)
        self.departures.sort(key=lambda flight: flight.actual_time)

        self.next_ready_arrival = 0
        self.next_ready_departure =0

    #Return a specified flight based on its ident
    def get(self, ident: str):
        for i in self.arrivals + self.departures:
            if i.ident == ident:
                return i

    #Returns next departure if it exists otherwise returns None
    def get_next_departure(self):       #Must check_departure_time() and compare time first
        if self.next_ready_departure < len(self.departures):
            temp = self.departures[self.next_ready_departure]
            self.next_ready_departure +=1
            return temp
        else:
            return None

    #Returns the time of the next departure it it exists, otherwise returns None
    def check_departure_time(self):
        if self.next_ready_departure < len(self.departures):
            return self.departures[self.next_ready_departure].actual_time
        else:
            return None

    #Returns next arrival if it exists otherwise returns None
    def get_next_arrival(self):  #Must check_arrival_time() and compare time first
        if self.next_ready_arrival < len(self.arrivals):
            temp = self.arrivals[self.next_ready_arrival]
            self.next_ready_arrival +=1
            return temp
        else:
            return None

    #Returns the time of the next arrival it it exists, otherwise returns None
    def check_arrival_time(self):
        if self.next_ready_arrival < len(self.arrivals):
            return self.arrivals[self.next_ready_arrival].actual_time
        else:
            return None

    #Generates the flights for the next run of the simulation
    def generate_flights(self,inbound_rate: int, outbound_rate: int, start_time: datetime, hours_to_generate: int = 1):
        # Example airport and airline codes
        home_airport = "LHR"
        other_airports = ["JFK", "CDG", "AMS", "FRA", "MAD", "BCN", "FCO", "DXB", "SIN", "HKG", "NRT", "LAX", "ORD", "ATL", "DFW", "MUC", "ZRH", "CPH", "OSL"]
        airlines = ["AA", "DL", "UA", "BA", "AF", "LH", "EK", "QR", "SQ", "CX","NH", "JL", "QF", "TK", "EY", "AC", "KL", "AZ", "IB", "ET","QA"]

        for hour in range(hours_to_generate):
                current_hour_start = start_time + timedelta(hours=hour)
                # Generate the Arrivals
                if inbound_rate > 0:
                    inbound_interval = 60 / inbound_rate
                    for i in range(inbound_rate):
                        # Calculate the exact minute for this flight
                        minute_offset = int(i * inbound_interval)
                        sched_time = current_hour_start + timedelta(minutes=minute_offset)
                        
                        # Create random flight details
                        ident = f"{airlines[random.randint(0,len(airlines)-1)]}{random.randint(100,9999)}"
                        origin = random.choice(other_airports)
                        destination = home_airport
                        
                        new_flight = flight.Flight(ident, origin, destination, sched_time, FlightType.ARRIVAL)
                        a = random.randint(1, 212) #Generate a health emergency every 1 in 212 flights
                        b = random.randint(1, 2000)  #Generate a mechanical failure every 1 in 2000 flights
                        if a == 1:
                            new_flight.status = EmergencyStatus.PASSENGER_HEALTH
                        else:
                            if b == 1:
                                new_flight.status = EmergencyStatus.MECHANICAL_FAILURE
                        self.arrivals.append(new_flight)  #Add the new flight to the arrivals list

                # Generate the outbound flights (Departures)
                if outbound_rate > 0:
                    outbound_interval = 60 / outbound_rate
                    for i in range(outbound_rate):
                        # Calculate the exact minute for this flight
                        minute_offset = int(i * outbound_interval)
                        sched_time = current_hour_start + timedelta(minutes=minute_offset)
                        #Create random flight details
                        ident = f"{airlines[random.randint(0,len(airlines)-1)]}{random.randint(100,9999)}"
                        origin = home_airport
                        destination = random.choice(other_airports)
                        
                        new_flight = flight.Flight(ident, origin, destination, sched_time, FlightType.DEPARTURE)
                        self.departures.append(new_flight)  #Add the new flight to the departures list

