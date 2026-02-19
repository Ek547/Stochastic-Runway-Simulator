
#placeholder
import backend
import flight

class Airport:
    landing_queue = None
    takeoff_queue = None
    landing_size = 0
    take_off = 0

    def __init__(self):
        pass

    #add to queue (linked_list)
    def add_to_landing(self,flight):
        if self.landing_queue == None:
            landing_queue = backend.holding_object(flight,flight.actual_time)
            self.landing_size =1
            return True
        else:
            temp = landing_queue
            while temp.next != None:
                if temp.flight.status >= flight.status:
                    temp  = temp.next
                else:
                    pass#insert into queue here
                    self.landing_size+=1
                    return False
            temp.next = backend.holding_object(flight,flight.actualtime)
            self.landing_size+=1
            return True
