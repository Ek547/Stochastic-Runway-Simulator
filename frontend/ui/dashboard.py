import time
import tkinter as tk

from frontend.ui.theme import *
from frontend.ui.stats_panel       import StatsPanel
from frontend.ui.simulation_canvas import SimulationCanvas
from frontend.ui.control_panel     import ControlPanel
from frontend.simulation.engine    import SimulationEngine
from airport import Airport
from datetime import datetime


TICK_MS = 50            


class Dashboard(tk.Frame):

    TITLE = "Airport Traffic Simulator"

    #Initialise the airport and the UI
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_ROOT, **kwargs)
        self._engine   = Airport(15,15,3,datetime.now())
        self._running  = False
        self._last_t   = time.time()
        self._after_id = None
        self._build()
        self._wire_engine()
        self.selected = None

                                                                                 
    #Build the screens of the UI
    def _build(self):
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=1)
        self.columnconfigure(0, weight=1)

        self._build_navbar(0)
        self._build_stats(1)
        self._build_main(2)

    #Display the navbar
    def _build_navbar(self, row):
        bar = tk.Frame(self, bg=BG_PANEL)
        bar.grid(row=row, column=0, sticky="ew")
        tk.Frame(bar, bg=DIVIDER, height=1).pack(side="bottom", fill="x")
        tk.Label(bar, text=self.TITLE, bg=BG_PANEL, fg=TEXT_PRIMARY, font=FONT_TITLE, pady=12).pack()

    #Display the stats panel at the top of the screen
    def _build_stats(self, row):
        wrapper = tk.Frame(self, bg=BG_ROOT)
        wrapper.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=(PAD, 0))
        wrapper.columnconfigure(0, weight=1)
        self._stats = StatsPanel(wrapper)
        self._stats.pack(fill="x")

    #Build the airport image
    def _build_main(self, row):
        main = tk.Frame(self, bg=BG_ROOT)
        main.grid(row=row, column=0, sticky="nsew", padx=PAD_LG, pady=PAD)
        main.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=0, minsize=CONTROL_W)

        #Generate the airport simulation                                  
        sim_card = tk.Frame(main, bg=DIVIDER, padx=1, pady=1)
        sim_card.grid(row=0, column=0, sticky="nsew", padx=(0, PAD))
        sim_card.rowconfigure(0, weight=1)
        sim_card.columnconfigure(0, weight=1)
        sim_inner = tk.Frame(sim_card, bg=BG_SIM)
        sim_inner.grid(row=0, column=0, sticky="nsew")
        sim_inner.rowconfigure(0, weight=1)
        sim_inner.columnconfigure(0, weight=1)
        self._sim = SimulationCanvas(
            sim_inner,
            engine=self._engine,
            on_select=self._on_aircraft_select,
        )
        self._sim.grid(row=0, column=0, sticky="nsew")

        #Generate the side panel                                     
        ctrl_card = tk.Frame(main, bg=DIVIDER, padx=1, pady=1)
        ctrl_card.grid(row=0, column=1, sticky="nsew")
        ctrl_card.rowconfigure(0, weight=1)
        ctrl_card.columnconfigure(0, weight=1)
        ctrl_inner = tk.Frame(ctrl_card, bg=BG_CONTROL)
        ctrl_inner.grid(row=0, column=0, sticky="nsew")
        ctrl_inner.rowconfigure(0, weight=1)
        ctrl_inner.columnconfigure(0, weight=1)
        self._ctrl = ControlPanel(
            ctrl_inner,
            engine=self._engine,
            on_start=self._start,
            on_stop=self._stop,
            on_restart=self._restart,
        )
        self._ctrl.grid(row=0, column=0, sticky="nsew")

                                                                                 
    #Ensure the backend and the frontend are both up to date
    def _wire_engine(self):
        e = self._engine
        e.on_stats_changed           = self._on_stats_changed
        e.on_aircraft_added          = self._on_aircraft_added
        e.on_aircraft_removed        = self._on_aircraft_removed
        e.on_aircraft_state_changed  = self._on_ac_state_changed
        e.on_runway_changed          = self._on_runway_changed

    #Updates the statistics in the backend
    def _on_stats_changed(self):
        stats = self._engine.stats
        self._stats.update_stats(stats)
        self._ctrl.update_metrics(stats)
        self._ctrl.update_aircraft_info(self.selected)

    #Runs if airplane is added to the simulation
    def _on_aircraft_added(self, ac):
        pass                                                         

    #Runs if a plane is removed 
    def _on_aircraft_removed(self, ac):
        self._sim.refresh_static()

    #Refresh as the plane moves through the system
    def _on_ac_state_changed(self, ac, old_state):
        self._sim.refresh_static()

    #Refresh the runway if it's mode or status changes
    def _on_runway_changed(self, rwy):
        self._sim.refresh_static()
        self._ctrl.sync_runway_dropdowns()

    #Display the plane information if it's selected
    def _on_aircraft_select(self, ac):
        self.selected = ac
        self._ctrl.update_aircraft_info(ac)

    #Start the simulation if it hasn't already started
    def _start(self):
        if not self._running:
            self._running = True
            self._last_t  = time.time()
            self._tick()

    #Stop the simulation when the stop button is pressed
    def _stop(self):
        self._running = False
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

    #Restart and reset everything when the restart button is pressed
    def _restart(self):
        self._stop()
        self._engine  = Airport(self._engine.inboundFlowRate,self._engine.outboundFlowRate,len(self._engine.runways),datetime.now())
        self._wire_engine()
        self._sim.engine   = self._engine
        self._ctrl.engine  = self._engine
        self._sim._hold_angles.clear()
        self._sim.refresh_static()
        self._on_stats_changed()
                                                                          
    #Tick function to update and display changes
    def _tick(self):
        if not self._running:
            return

        #Calculate how long it was running for
        now  = time.time()
        dt   = now - self._last_t
        self._last_t = now

        # Propagates the actual time delta into the airport engine directly
        self._engine.tick(dt)
        
        # Calculates visual timing and animations based on the continuous physics step
        total_s = int(self._engine.sim_time)
        self._sim.set_time(total_s // 60, total_s % 60)
        self._sim.animate_frame(dt * self._engine.speed_mult)
        
        # Updates the visual figures
        self._on_stats_changed() 
        self._after_id = self.after(TICK_MS, self._tick)
