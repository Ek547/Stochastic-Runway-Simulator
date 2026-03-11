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
    
    def calcAvgWaitTakeoff(self):
        if self.totalTakeoff != 0:
            return round(self.totalWaitTakeoff / self.totalTakeoff, 2)
        return 0
        
    
    def calcAvgWaitLanding(self):
        if self.totalLanding != 0:
            return round(self.totalWaitLanding / self.totalLanding, 2)
        return 0
    
    def calcAvgDelayTakeoff(self):
        if self.totalTakeoff != 0:
            return round(self.totalDelayTakeoff / self.totalTakeoff, 2)
        return 0
    
    def calcAvgDelayLanding(self):
        if self.totalLanding != 0:
            return round(self.totalDelayLanding / self.totalLanding, 2)
        return 0
    

    def calcAvgDelaySummary(self):
        if self.totalLanding + self.totalTakeoff != 0:
            return (self.totalDelayTakeoff+self.totalDelayLanding)/(self.totalLanding + self.totalTakeoff)
        return 0
    
    def calcAvgWaitSummary(self):
        if self.totalLanding + self.totalTakeoff != 0:
            return (self.totalWaitTakeoff+self.totalWaitLanding)/(self.totalLanding + self.totalTakeoff)
        return 0


    def takeoff(self, plane, current_time: datetime.datetime):
        self.totalTakeoff += 1
        self.totalWaitTakeoff += plane.getWaitTime(current_time)
        delay = round((current_time - plane.scheduled_time).total_seconds() / 60.0, 2)
        if delay < 0:
            delay = 0
        if delay > self.maxDelayTakeoff :
            self.maxDelayTakeoff = delay
        self.totalDelayTakeoff += delay

    def landing(self, plane, current_time: datetime.datetime):
        self.totalLanding += 1
        self.totalWaitLanding += plane.getWaitTime(current_time)
        delay = round((current_time - plane.scheduled_time).total_seconds() / 60.0, 2)
        if delay < 0:
            delay = 0
        if delay > self.maxDelayLanding :
            self.maxDelayLanding = delay
        self.totalDelayLanding += delay

    def takeoffQueueLength(self, l: int):
        self.numTakeoff =l
        if l > self.maxTakeOff:
            self.maxTakeOff = l

    def landingQueueLength(self, l: int):
        self.numHolding = l
        if l > self.maxLanding:
            self.maxLanding = l
    
    def cancel(self):
        self.cancelled += 1
        self.planes_in_system -=1


    def divert(self):
        self.diverted += 1
        self.planes_in_system -=1

        

    

    