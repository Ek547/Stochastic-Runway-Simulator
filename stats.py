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
    
    def calcAvgWaitTakeoff(self):
        if self.totalTakeoff != 0:
            return self.totalWaitTakeoff / self.totalTakeoff
        return 0
        
    
    def calcAvgWaitLanding(self):
        if self.totalLanding != 0:
            return self.totalWaitLanding / self.totalLanding
        return 0
    
    def calcAvgDelayTakeoff(self):
        if self.totalTakeoff != 0:
            return self.totalDelayTakeoff / self.totalTakeoff
        return 0
    
    def calcAvgDelayLanding(self):
        if self.totalLanding != 0:
            return self.totalDelayLanding / self.totalLanding
        return 0
    
    def takeoff(self, plane, current_time: datetime.datetime):
        self.totalTakeoff += 1
        self.totalWaitTakeoff += plane.getWaitTime(current_time)
        delay = (current_time - plane.scheduled_time).total_seconds() / 60.0
        if delay < 0:
            delay = 0
        if delay > self.maxDelayTakeoff :
            self.maxDelayTakeoff = delay
        self.totalDelayTakeoff += delay

    def landing(self, plane, current_time: datetime.datetime):
        self.totalLanding += 1
        self.totalWaitLanding += plane.getWaitTime(current_time)
        delay = (current_time - plane.scheduled_time).total_seconds() / 60.0
        if delay < 0:
            delay = 0
        if delay > self.maxDelayLanding :
            self.maxDelayLanding = delay
        self.totalDelayLanding += delay

    #Update the statistics for the takeoff queue
    def take_off_queueLength(self, length: int):
        self.numTakeoff = length 
        if length > self.maxTakeOff:
            self.maxTakeOff = length

    def landingQueueLength(self, l: int):
        if l > self.maxLanding:
            self.maxLanding = l
    
    def cancel(self):
        self.cancelled += 1

    def divert(self):
        self.diverted += 1

        

    

    