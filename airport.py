
#placeholder
import backend
import flight

class Airport:
    landing_queue = None
    takeoff_queue = None


    def __init__(self):
        pass


    def add_to_landing(self,flight):
        if self.landing_queue == None:
            landing_queue = backend.holding_object(flight,flight.actual_time)
        else:
            temp = landing_queue
            while temp.next != None:
                if temp.flight.status >= flight.status:
                    temp  = temp.next
                   