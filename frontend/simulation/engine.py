

import random
from typing import Callable
from frontend.simulation.models import (
    Aircraft, AircraftState, Runway, RunwayMode, RunwayStatus,
)

                                         
LANDING_DURATION   = 20.0                                        
TAXI_DURATION      = 15.0                            
TAKEOFF_DURATION   = 18.0                             
HOLDING_ORBIT_TIME = 30.0                                                     
MAX_HOLDING_TIME   = 180.0                                   
FUEL_BURN_RATE     = 0.015                                        


class SimulationEngine:
    """
    Manages all aircraft and runways.
    Thread-safe via GIL (runs inside tkinter's after() loop on main thread).
    """

    def __init__(self):
        self.runways: list[Runway] = [
            Runway("R091", RunwayMode.LANDING),
            Runway("R034", RunwayMode.TAKEOFF),
        ]
        self.aircraft: dict[str, Aircraft] = {}                        
        self.sim_time: float = 0.0                         
        self.speed_mult: float = 1.0
        self.inbound_rate: float = 5.0                                   
        self.outbound_rate: float = 5.0
        self._arrival_accum: float = 0.0
        self._metrics: dict = {
            "total_landed": 0,
            "total_departed": 0,
            "total_diverted": 0,
            "total_cancelled": 0,
            "delay_total": 0.0,
            "delay_count": 0,
            "max_delay": 0.0,
            "wait_total": 0.0,
            "wait_count": 0,
        }

                                        
        self.on_aircraft_added:   Callable[[Aircraft], None] | None = None
        self.on_aircraft_removed: Callable[[Aircraft], None] | None = None
        self.on_aircraft_state_changed: Callable[[Aircraft, AircraftState], None] | None = None
        self.on_stats_changed:    Callable[[], None] | None = None
        self.on_runway_changed:   Callable[[Runway], None] | None = None

                                                                                 

    def add_runway(self):
        idx = len(self.runways)
        name = f"R{idx:03d}"
        rwy = Runway(name, RunwayMode.MIXED)
        self.runways.append(rwy)
        if self.on_runway_changed:
            self.on_runway_changed(rwy)

    def remove_runway(self):
        if len(self.runways) > 1:
            rwy = self.runways.pop()
            if self.on_runway_changed:
                self.on_runway_changed(rwy)

    def set_runway_mode(self, runway_name: str, mode: RunwayMode):
        rwy = self._get_runway(runway_name)
        if rwy:
            rwy.mode = mode
            if self.on_runway_changed:
                self.on_runway_changed(rwy)

    def set_runway_status(self, runway_name: str, status: RunwayStatus):
        rwy = self._get_runway(runway_name)
        if rwy:
            rwy.status = status
            if self.on_runway_changed:
                self.on_runway_changed(rwy)

    def spawn_emergency(self):
        """Force-add an emergency aircraft to the holding pattern."""
        ac = Aircraft.generate(int(self.sim_time // 60))
        ac.is_emergency = True
        ac.state = AircraftState.HOLDING
        ac.fuel_remaining = random.uniform(5, 20)
        self._add_aircraft(ac)

    def trigger_cancel(self, callsign: str):
        ac = self.aircraft.get(callsign)
        if ac and ac.state in (AircraftState.HOLDING, AircraftState.TAKEOFF_Q):
            old = ac.state
            ac.state = AircraftState.DIVERTED
            self._metrics["total_cancelled"] += 1
            self._state_changed(ac, old)
            self._schedule_removal(ac)

    def tick(self, dt_real: float):
        """
        Advance simulation by dt_real seconds of wall-clock time.
        speed_mult converts to sim-seconds.
        """
        dt = dt_real * self.speed_mult
        self.sim_time += dt

        self._spawn_aircraft(dt)
        self._update_runways(dt)
        self._update_aircraft(dt)

        if self.on_stats_changed:
            self.on_stats_changed()

                                                                                 

    def _spawn_aircraft(self, dt: float):
                                             
        rate_per_sec = self.inbound_rate / 3600.0
        self._arrival_accum += rate_per_sec * dt
        while self._arrival_accum >= 1.0:
            self._arrival_accum -= 1.0
            ac = Aircraft.generate(int(self.sim_time // 60))
            self._add_aircraft(ac)

    def _add_aircraft(self, ac: Aircraft):
        self.aircraft[ac.callsign] = ac
        if self.on_aircraft_added:
            self.on_aircraft_added(ac)

                                                                                 

    def _update_runways(self, dt: float):
        for rwy in self.runways:
            if rwy.occupied_by:
                rwy.occupancy_timer -= dt
                if rwy.occupancy_timer <= 0:
                    rwy.occupied_by = ""
                    rwy.occupancy_timer = 0.0

    def _occupy_runway(self, rwy: Runway, callsign: str, duration: float):
        rwy.occupied_by = callsign
        rwy.occupancy_timer = duration

                                                                                 

    def _update_aircraft(self, dt: float):
        to_remove = []
        for ac in list(self.aircraft.values()):
            ac.state_timer += dt
            self._tick_aircraft(ac, dt)
            if ac.state in (AircraftState.DEPARTED, AircraftState.DIVERTED):
                to_remove.append(ac)

        for ac in to_remove:
            del self.aircraft[ac.callsign]
            if self.on_aircraft_removed:
                self.on_aircraft_removed(ac)

    def _tick_aircraft(self, ac: Aircraft, dt: float):
        match ac.state:
            case AircraftState.HOLDING:
                self._tick_holding(ac, dt)
            case AircraftState.LANDING:
                self._tick_landing(ac, dt)
            case AircraftState.LANDED:
                self._tick_landed(ac, dt)
            case AircraftState.TAXIING:
                self._tick_taxiing(ac, dt)
            case AircraftState.TAKEOFF_Q:
                self._tick_takeoff_queue(ac, dt)
            case AircraftState.TAKING_OFF:
                self._tick_taking_off(ac, dt)

    def _tick_holding(self, ac: Aircraft, dt: float):
                   
        ac.fuel_remaining = max(0, ac.fuel_remaining - FUEL_BURN_RATE * dt)

                                   
        if ac.is_emergency or ac.fuel_remaining < 10:
            ac.is_emergency = True
            self._try_land(ac)
            return

                                               
        if ac.state_timer > MAX_HOLDING_TIME:
            if random.random() < 0.001 * dt:
                self._divert(ac)
                return

                     
        self._try_land(ac)

    def _try_land(self, ac: Aircraft):
        for rwy in self.runways:
            if rwy.accepts_landing:
                old = ac.state
                ac.state = AircraftState.LANDING
                ac.state_timer = 0
                ac.assigned_runway = rwy.name
                ac.altitude = 0
                ac.ground_speed = 140
                ac.total_delay += max(0, (self.sim_time / 60) - ac.scheduled_arrival)
                self._occupy_runway(rwy, ac.callsign, LANDING_DURATION)
                self._state_changed(ac, old)
                return

    def _tick_landing(self, ac: Aircraft, dt: float):
        ac.ground_speed = max(0, ac.ground_speed - 4 * dt)
        if ac.state_timer >= LANDING_DURATION:
            old = ac.state
            ac.state = AircraftState.LANDED
            ac.state_timer = 0
            ac.ground_speed = 20
            ac.actual_arrival = int(self.sim_time // 60)
            self._metrics["total_landed"] += 1
            delay = ac.total_delay
            self._metrics["delay_total"] += delay
            self._metrics["delay_count"] += 1
            if delay > self._metrics["max_delay"]:
                self._metrics["max_delay"] = delay
            self._state_changed(ac, old)

    def _tick_landed(self, ac: Aircraft, dt: float):
        if ac.state_timer >= TAXI_DURATION:
            old = ac.state
                                                         
            if random.random() < (self.outbound_rate / (self.outbound_rate + 5)):
                ac.state = AircraftState.TAKEOFF_Q
            else:
                ac.state = AircraftState.DEPARTED
            ac.state_timer = 0
            self._state_changed(ac, old)

    def _tick_taxiing(self, ac: Aircraft, dt: float):
        if ac.state_timer >= TAXI_DURATION:
            old = ac.state
            ac.state = AircraftState.DEPARTED
            ac.state_timer = 0
            self._metrics["total_departed"] += 1
            self._state_changed(ac, old)

    def _tick_takeoff_queue(self, ac: Aircraft, dt: float):
        wait_start = ac.state_timer
        self._metrics["wait_total"] += dt
        self._metrics["wait_count"] = max(1, self._metrics["wait_count"])
        self._try_takeoff(ac)

    def _try_takeoff(self, ac: Aircraft):
        for rwy in self.runways:
            if rwy.accepts_takeoff:
                old = ac.state
                ac.state = AircraftState.TAKING_OFF
                ac.state_timer = 0
                ac.ground_speed = 0
                ac.assigned_runway = rwy.name
                self._occupy_runway(rwy, ac.callsign, TAKEOFF_DURATION)
                self._state_changed(ac, old)
                return

    def _tick_taking_off(self, ac: Aircraft, dt: float):
        ac.ground_speed = min(180, ac.ground_speed + 10 * dt)
        if ac.state_timer >= TAKEOFF_DURATION:
            old = ac.state
            ac.state = AircraftState.DEPARTED
            ac.state_timer = 0
            self._metrics["total_departed"] += 1
            self._state_changed(ac, old)

    def _divert(self, ac: Aircraft):
        old = ac.state
        ac.state = AircraftState.DIVERTED
        self._metrics["total_diverted"] += 1
        self._state_changed(ac, old)
        self._schedule_removal(ac)

    def _schedule_removal(self, ac: Aircraft):
                                                                      
        pass

    def _state_changed(self, ac: Aircraft, old: AircraftState):
        if self.on_aircraft_state_changed:
            self.on_aircraft_state_changed(ac, old)

                                                                                 

    @property
    def stats(self) -> dict:
        holding   = sum(1 for a in self.aircraft.values() if a.state == AircraftState.HOLDING)
        takeoff_q = sum(1 for a in self.aircraft.values() if a.state == AircraftState.TAKEOFF_Q)
        diverted  = self._metrics["total_diverted"]
        cancelled = self._metrics["total_cancelled"]
        total_in_system = len(self.aircraft)

        dc = max(1, self._metrics["delay_count"])
        wc = max(1, self._metrics["wait_count"])

        return {
            "in_system":        total_in_system,
            "holding":          holding,
            "takeoff_queue":    takeoff_q,
            "diversions":       diverted,
            "cancellations":    cancelled,
            "max_delay":        round(self._metrics["max_delay"], 1),
            "avg_delay":        round(self._metrics["delay_total"] / dc, 1),
            "avg_wait":         round(self._metrics["wait_total"] / wc / 60, 1),
            "total_landed":     self._metrics["total_landed"],
            "total_departed":   self._metrics["total_departed"],
        }

                                                                                 

    def _get_runway(self, name: str) -> Runway | None:
        return next((r for r in self.runways if r.name == name), None)
