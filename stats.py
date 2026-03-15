import datetime

class Stats:
    def __init__(self):
        self.maxTakeOff = 0
        self.maxLanding = 0
        self.cancelled = 0
        self.diverted = 0
        self.totalTakeoff = 0
        self.totalLanding = 0
        self.totalWaitTakeoff = 0
        self.avgWaitLanding = 0
        self.totalWaitLanding = 0
        self.maxDelayTakeoff = 0
        self.maxDelayLanding = 0
        self.totalDelayTakeoff = 0
        self.totalDelayLanding = 0
        self.planes_in_system = 0
        self.numHolding = 0
        self.numTakeoff = 0
    
    #Calculate the average wait time to takeoff
    def calcAvgWaitTakeoff(self):
        if self.totalTakeoff != 0:
            return round(self.totalWaitTakeoff / self.totalTakeoff, 2)
        return 0
        
    #Calculate the average wait time to land
    def calcAvgWaitLanding(self):
        if self.totalLanding != 0:
            return round(self.totalWaitLanding / self.totalLanding, 2)
        return 0
    
    #Calculate the average delay for takeoffs
    def calcAvgDelayTakeoff(self):
        if self.totalTakeoff != 0:
            return round(self.totalDelayTakeoff / self.totalTakeoff, 2)
        return 0
    
    #Calculate the average delay for landings
    def calcAvgDelayLanding(self):
        if self.totalLanding != 0:
            return round(self.totalDelayLanding / self.totalLanding, 2)
        return 0
    
    #Calculate the overall average delay for summary in the UI
    def calcAvgDelaySummary(self):
        if self.totalLanding + self.totalTakeoff != 0:
            return (self.totalDelayTakeoff+self.totalDelayLanding)/(self.totalLanding + self.totalTakeoff)
        return 0
    
    #Calculate the overall average wait for summary in the UI
    def calcAvgWaitSummary(self):
        if self.totalLanding + self.totalTakeoff != 0:
            return (self.totalWaitTakeoff+self.totalWaitLanding)/(self.totalLanding + self.totalTakeoff)
        return 0

    #Update the statistics when a flight takes off
    def takeoff(self, plane, current_time: datetime.datetime):
        self.totalTakeoff += 1
        self.totalWaitTakeoff += plane.getWaitTime(current_time)
        delay = round((current_time - plane.scheduled_time).total_seconds() / 60.0, 2)
        if delay < 0:
            delay = 0
        if delay > self.maxDelayTakeoff :
            self.maxDelayTakeoff = delay
        self.totalDelayTakeoff += delay

    #Update the statistics when a flight lands
    def landing(self, plane, current_time: datetime.datetime):
        self.totalLanding += 1
        self.totalWaitLanding += plane.getWaitTime(current_time)
        delay = round((current_time - plane.scheduled_time).total_seconds() / 60.0, 2)
        if delay < 0:
            delay = 0
        if delay > self.maxDelayLanding :
            self.maxDelayLanding = delay
        self.totalDelayLanding += delay

    #Update the statistics for the takeoff queue
    def takeoffQueueLength(self, length: int):
        self.numTakeoff = length 
        if length > self.maxTakeOff:
            self.maxTakeOff = length

    #Update the statistics for the holding pattern
    def landingQueueLength(self, length: int):
        self.numHolding = length
        if length > self.maxLanding:
            self.maxLanding = length
    
    #Update the statistics when a plane is cancelled
    def cancel(self):
        self.cancelled += 1
        self.planes_in_system -=1

    #Update the statistics when a plane is diverted
    def divert(self):
        self.diverted += 1
        self.planes_in_system -=1

        

    

    