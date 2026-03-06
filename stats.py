import datetime

class Statistics:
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
        self.maxDelayTakeOff = 0
        self.maxDelayLanding = 0
        self.totalDelayTakeoff = 0
        self.totalDelayLanding = 0
    
    def calcAvgWaitTakeoff(self):
        return self.totalWaitTakeoff / self.totalTakeoff
    
    def calcAvgWaitLanding(self):
        return self.totalWaitLanding / self.totalLanding
    
    def calcAvgDelayTakeoff(self):
        return self.totalDelayTakeoff / self.totalTakeoff
    
    def calcAvgDelayLanding(self):
        return self.totalDelayLanding / self.totalLanding
    
    def takeoff(self, plane, current_time: datetime.datetime):
        self.totalTakeoff += 1
        self.totalWaitTakeoff += plane.getWaitTime()
        delay = (current_time - plane.scheduled_time).total_seconds() / 60.0
        if delay < 0:
            delay = 0
        if delay > self.maxDelayTakeOff :
            self.maxDelayTakeOff = delay
        self.totalDelayTakeoff += delay

    def landing(self, plane, current_time: datetime.datetime):
        self.totalLanding += 1
        self.totalWaitLanding += plane.getWaitTime()
        delay = (current_time - plane.scheduled_time).total_seconds() / 60.0
        if delay < 0:
            delay = 0
        if delay > self.maxDelayLanding :
            self.maxDelayLanding = delay
        self.totalDelayLanding += delay

    def takeoffQueueLength(self, l: int):
        if l > self.maxTakeOff:
            self.maxTakeOff = l

    def landingQueueLength(self, l: int):
        if l > self.maxLanding:
            self.maxLanding = l
    
    def cancel(self):
        self.cancelled += 1

    def divert(self):
        self.diverted += 1

        

    

    