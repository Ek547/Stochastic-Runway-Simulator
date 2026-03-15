import csv
import os
import tkinter as tk
from tkinter import ttk, filedialog
from frontend.ui.theme import *
from enums import RunwayMode,RunwayStatus


class ControlPanel(tk.Frame):

    def __init__(self, parent, engine=None, on_start=None, on_stop=None,
                 on_restart=None, **kwargs):
        super().__init__(parent, bg=BG_CONTROL, **kwargs)
        self.engine     = engine
        self.on_start   = on_start
        self.on_stop    = on_stop
        self.on_restart = on_restart

        #Airport information
        self._inbound_var  = tk.IntVar(value=15)
        self._outbound_var = tk.IntVar(value=15)
        self._speed_var    = tk.IntVar(value=1)
        self._runway_count = tk.IntVar(value=3)

        #Information about the planes                 
        self._ac_callsign   = tk.StringVar(value="—")
        self._ac_origin     = tk.StringVar(value="—")
        self._ac_dest       = tk.StringVar(value="—")
        self._ac_altitude   = tk.StringVar(value="—")
        self._ac_speed      = tk.StringVar(value="—")
        self._ac_fuel       = tk.StringVar(value="—")
        self._ac_state      = tk.StringVar(value="—")
        self._ac_emergency  = tk.StringVar(value="")

        #Statistics information            
        self._m_max_delay   = tk.StringVar(value="0.0 min")
        self._m_avg_delay   = tk.StringVar(value="0.0 min")
        self._m_avg_wait    = tk.StringVar(value="0.0 min")
        self._m_landed      = tk.StringVar(value="0")
        self._m_departed    = tk.StringVar(value="0")

        #Runways
        self._runway_widgets: list[dict] = []                                  
        self._build()

                                                                                 
    #Create the tkinter UI
    def _build(self):
        #Create the screen                  
        outer = tk.Frame(self, bg=BG_CONTROL)
        outer.pack(fill="both", expand=True)        
        tk.Frame(outer, bg=DIVIDER, width=1).pack(side="left", fill="y")

        scroll_canvas = tk.Canvas(outer, bg=BG_CONTROL, highlightthickness=0, width=CONTROL_W)
        scroll_canvas.pack(side="left", fill="both", expand=True)

        #Create the scroll bar
        sb = tk.Scrollbar(outer, orient="vertical", command=scroll_canvas.yview)
        sb.pack(side="right", fill="y")
        scroll_canvas.configure(yscrollcommand=sb.set)

        self._inner = tk.Frame(scroll_canvas, bg=BG_CONTROL)
        win_id = scroll_canvas.create_window((0, 0), window=self._inner, anchor="nw", width=CONTROL_W)

        #Define what happens if window size changes
        def _on_configure(e):
            scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        self._inner.bind("<Configure>", _on_configure)
        scroll_canvas.bind("<Configure>", lambda e: scroll_canvas.itemconfig(win_id, width=e.width))

        #Define what the scroll wheel does                 
        def _wheel(e):
            scroll_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        scroll_canvas.bind_all("<MouseWheel>", _wheel)

        #Create the control buttons and the control panel
        f = self._inner
        row = 0                                                                    
        row = self._section(f, "CONTROLS", row)
        row = self._action_buttons(f, row)
        row = self._speed_buttons(f, row)
        row = self._divider(f, row)                                                                     
        row = self._section(f, "FLOW RATE", row)
        row = self._slider(f, "Inbound / hr",  self._inbound_var,  1, 100, row, command=self._on_inbound_change)
        row = self._slider(f, "Outbound / hr", self._outbound_var, 1, 100, row, command=self._on_outbound_change)
        row = self._divider(f, row)

        #Create the runway controls                                                          
        row = self._section(f, "RUNWAYS", row)
        row = self._slider(f, "Active Runways", self._runway_count, 1, 10, row, command=self._on_runway_count_change)

        self._runway_detail_frame = tk.Frame(f, bg=BG_CONTROL)
        self._runway_detail_frame.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=2)
        f.columnconfigure(0, weight=1)
        row += 1
        self._rebuild_runway_widgets()
        row = self._divider(f, row)

        #Create the button for creating emergencies                                                                     
        row = self._section(f, "EMERGENCY", row)
        emg_btn = tk.Label(f, text="⚠ Declare Emergency", bg=ACCENT_RED, fg=TEXT_ON_ACCENT, font=FONT_BTN, pady=8, cursor="hand2", relief="flat")
        emg_btn.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=4)
        emg_btn.bind("<Button-1>", lambda e: self._on_emergency())
        row += 1
        row = self._divider(f, row)

        #Create the section to see information about planes                                                                     
        row = self._section(f, "AIRCRAFT INFO", row)
        row = self._info_field(f, "Callsign",    self._ac_callsign,  row)
        row = self._info_field(f, "Origin",      self._ac_origin,    row)
        row = self._info_field(f, "Destination", self._ac_dest,      row)
        row = self._info_field(f, "Altitude (ft)",self._ac_altitude,  row)
        row = self._info_field(f, "Speed (kts)", self._ac_speed,     row)
        row = self._info_field(f, "Fuel (mins)",    self._ac_fuel,      row)
        row = self._info_field(f, "Status",      self._ac_state,     row)

        self._emg_label = tk.Label(f, textvariable=self._ac_emergency, bg=BG_CONTROL, fg=ACCENT_RED, font=FONT_BTN)
        self._emg_label.grid(row=row, column=0, sticky="w", padx=PAD_LG)
        row += 1
        row = self._divider(f, row)

        #Create the section to see statistics about the airport                                                                    
        row = self._section(f, "METRICS", row)
        row = self._info_field(f, "Max Delay",   self._m_max_delay,  row)
        row = self._info_field(f, "Avg Delay",   self._m_avg_delay,  row)
        row = self._info_field(f, "Avg Wait",    self._m_avg_wait,   row)
        row = self._info_field(f, "Total Landed",self._m_landed,     row)
        row = self._info_field(f, "Total Departed", self._m_departed, row)

        dl_btn = tk.Label(f, text="↓ Download Report", bg=ACCENT_BLUE, fg=TEXT_ON_ACCENT, font=FONT_BTN, pady=8, cursor="hand2", relief="flat")
        dl_btn.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=8)
        dl_btn.bind("<Button-1>", lambda e: self._download_metrics())
        row += 1

                                                                                 
    #Create a section given the frame, title and row number
    def _section(self, f, text, row):
        tk.Label(f, text=text, bg=BG_CONTROL, fg=TEXT_TERTIARY,
                 font=("Helvetica Neue", 8, "bold"), anchor="w"
                 ).grid(row=row, column=0, sticky="w", padx=PAD_LG,
                        pady=(PAD_LG, 2))
        return row + 1

    #Create a divider given the frame and row number
    def _divider(self, f, row):
        tk.Frame(f, bg=DIVIDER, height=1).grid(row=row, column=0, sticky="ew",
                                                padx=PAD_LG, pady=4)
        return row + 1

    #Create the buttons to start and stop the simulation
    def _action_buttons(self, f, row):
        fr = tk.Frame(f, bg=BG_CONTROL)
        fr.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=2)
        fr.columnconfigure((0, 1, 2), weight=1)

        self._start_btn   = self._btn(fr, "▶ Start",   ACCENT_GREEN, 0,
                                       cmd=self._on_start)
        self._stop_btn    = self._btn(fr, "■ Stop",    ACCENT_RED,   1,
                                       cmd=self._on_stop)
        self._restart_btn = self._btn(fr, "↺ Restart", BG_RUNWAY,    2,
                                       cmd=self._on_restart_click,
                                       fg=TEXT_PRIMARY)
        return row + 1

    #Create the buttons to control the speed of the simulation
    def _speed_buttons(self, f, row):
        fr = tk.Frame(f, bg=BG_CONTROL)
        fr.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=(4, 6))
        fr.columnconfigure((0, 1, 2), weight=1)
        self._speed_btns = []
        for col, (lbl, val) in enumerate([("1×", 1), ("5×", 5), ("10×", 10)]):
            bg = ACCENT_BLUE if val == 1 else BG_RUNWAY
            fg = TEXT_ON_ACCENT if val == 1 else TEXT_SECONDARY
            b = tk.Label(fr, text=lbl, bg=bg, fg=fg, font=FONT_BTN,
                         pady=6, cursor="hand2")
            b.grid(row=0, column=col, sticky="ew", padx=2)
            b.bind("<Button-1>", lambda e, v=val: self._set_speed(v))
            self._speed_btns.append((b, val))
        return row + 1

    #Define how a button looks and works
    def _btn(self, parent, text, bg, col, cmd=None, fg=TEXT_ON_ACCENT):
        b = tk.Label(parent, text=text, bg=bg, fg=fg, font=FONT_BTN,
                     pady=8, cursor="hand2", relief="flat")
        b.grid(row=0, column=col, sticky="ew", padx=2)
        if cmd:
            b.bind("<Button-1>", lambda e: cmd())
        return b

    #Define how a slider looks and works
    def _slider(self, f, label, var, lo, hi, row, command=None):
        fr = tk.Frame(f, bg=BG_CONTROL)
        fr.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=(4, 0))
        hdr = tk.Frame(fr, bg=BG_CONTROL)
        hdr.pack(fill="x")
        tk.Label(hdr, text=label, bg=BG_CONTROL, fg=TEXT_SECONDARY, font=FONT_LABEL, anchor="w").pack(side="left")
        val_lbl = tk.Label(hdr, textvariable=var, bg=BG_CONTROL,
                            fg=ACCENT_BLUE, font=("Helvetica Neue", 10, "bold"))
        val_lbl.pack(side="right")
        inner = tk.Frame(fr, bg=BG_CONTROL)
        inner.pack(fill="x")
        tk.Label(inner, text=str(lo), bg=BG_CONTROL, fg=TEXT_TERTIARY, font=FONT_TINY).pack(side="left")
        tk.Scale(inner, from_=lo, to=hi, orient="horizontal", variable=var,
                 bg=BG_CONTROL, fg=ACCENT_BLUE, troughcolor=BG_RUNWAY,
                 highlightthickness=0, showvalue=False, sliderrelief="flat",
                 command=command).pack(side="left", fill="x", expand=True)
        tk.Label(inner, text=str(hi), bg=BG_CONTROL, fg=TEXT_TERTIARY, font=FONT_TINY).pack(side="left")
        return row + 1

    #Define how information fields look
    def _info_field(self, f, label, var, row):
        fr = tk.Frame(f, bg=BG_INFO)
        fr.grid(row=row, column=0, sticky="ew", padx=PAD_LG, pady=1)
        tk.Label(fr, text=label, bg=BG_INFO, fg=TEXT_SECONDARY,
                 font=FONT_TINY, width=14, anchor="w").pack(side="left", padx=6, pady=3)
        tk.Label(fr, textvariable=var, bg=BG_INFO, fg=TEXT_PRIMARY,
                 font=FONT_SMALL, anchor="w").pack(side="left", padx=4)
        return row + 1                                                                             

    #Function to make the runways and update them when any changes occur
    def _rebuild_runway_widgets(self):
        f = self._runway_detail_frame
        for w in f.winfo_children(): #Get rid of the old widgets
            w.destroy()
        self._runway_widgets.clear()

        if not self.engine:
            return

        #Generate each new runway
        for rwy in self.engine.runways:
            lbl = tk.Label(f, text=rwy.number, bg=BG_CONTROL, fg=TEXT_PRIMARY, font=FONT_HEADING, anchor="w")
            lbl.pack(fill="x", padx=0, pady=(6, 0))

            mode_var = tk.StringVar(value=rwy.mode.value)
            status_var = tk.StringVar(value=rwy.status.value)

            #Get the mode from where it has been input in the control panel
            mode_lbl = tk.Label(f, text="Mode", bg=BG_CONTROL, fg=TEXT_SECONDARY, font=FONT_TINY, anchor="w")
            mode_lbl.pack(fill="x")
            mode_cb = ttk.Combobox(f, textvariable=mode_var, state="readonly",
                                    values=[m.value for m in RunwayMode], font=FONT_SMALL)
            mode_cb.pack(fill="x", pady=1)
            mode_cb.bind("<<ComboboxSelected>>",
                         lambda e, r=rwy, v=mode_var: self._on_mode_change(r, v))

            #Get the status from where it has been input in the control panel
            st_lbl = tk.Label(f, text="Status", bg=BG_CONTROL, fg=TEXT_SECONDARY, font=FONT_TINY, anchor="w")
            st_lbl.pack(fill="x")
            status_cb = ttk.Combobox(f, textvariable=status_var, state="readonly",
                                      values=[s.value for s in RunwayStatus], font=FONT_SMALL)
            status_cb.pack(fill="x", pady=1)
            status_cb.bind("<<ComboboxSelected>>",
                           lambda e, r=rwy, v=status_var: self._on_status_change(r, v))

            #Add the runway back to the list of runway widgets
            self._runway_widgets.append({
                "rwy": rwy, "mode_var": mode_var, "status_var": status_var
            })

    #Function called when the start button is pressed                                                                              
    def _on_start(self):
        if self.on_start:
            self.on_start()
        self._start_btn.configure(bg=ACCENT_GREEN)

    #Function called when the stop button is pressed
    def _on_stop(self):
        if self.on_stop:
            self.on_stop()

    #Function called when the restart button is pressed
    def _on_restart_click(self):
        if self.on_restart:
            self.on_restart()
        self._rebuild_runway_widgets()

    #Sets the speed based on the input from the user
    def _set_speed(self, val):
        self._speed_var.set(val)
        if self.engine:
            self.engine.speed_mult = val
        for btn, v in self._speed_btns:
            if v == val:
                btn.configure(bg=ACCENT_BLUE, fg=TEXT_ON_ACCENT)  #Change the colour of the selected speed
            else:
                btn.configure(bg=BG_RUNWAY, fg=TEXT_SECONDARY)

    #Change the inbound flow rate in the backend
    def _on_inbound_change(self, v=None):
        if self.engine:
            self.engine.set_inbound_flow_rate(self._inbound_var.get())

    #Change the outbound flow rate in the backend
    def _on_outbound_change(self, v=None):
        if self.engine:
            self.engine.set_outbound_flow_rate(self._outbound_var.get())

    #Add extra runways to the backend
    def _on_runway_count_change(self, v=None):
        if not self.engine:
            return
        target = self._runway_count.get()
        while len(self.engine.runways) < target:
            self.engine.add_runway()
        while len(self.engine.runways) > target:
            self.engine.remove_runway()
        self._rebuild_runway_widgets()

    #Update the backend with the new runway mode
    def _on_mode_change(self, rwy, var):
        from enums import RunwayMode
        if self.engine:
            self.engine.set_runway_mode(rwy.number, RunwayMode(var.get()))

    #Update the backend with the new runway status
    def _on_status_change(self, rwy, var):
        from enums import RunwayStatus
        if self.engine:
            self.engine.set_runway_status(rwy.number, RunwayStatus(var.get()))

    #Generate a new emergency when the emergency button is pressed
    def _on_emergency(self):
        if self.engine:
            self.engine.spawn_emergency()

    #Download the report 
    def _download_metrics(self):
        if not self.engine:
            return
        self.engine.generateReport()
        self.engine.generateCompareReport()

    #Gets the plane info from the backend to display when a plane is selected, otherwise sets all variables to -                                                                           
    def update_aircraft_info(self, ac):
        if ac is None:
            for var in (self._ac_callsign, self._ac_origin, self._ac_dest,
                        self._ac_altitude, self._ac_speed, self._ac_fuel,
                        self._ac_state):
                var.set("—")
            self._ac_emergency.set("")
        else:
            self._ac_callsign.set(ac.ident)
            self._ac_origin.set(ac.origin)
            self._ac_dest.set(ac.destination)
            self._ac_altitude.set(f"{ac.altitude:.0f} ft")
            self._ac_speed.set(f"{ac.ground_speed:.0f} kts")
            self._ac_fuel.set(f"{ac.fuel_litres:.1f} min")
            self._ac_state.set(ac.location.value.replace("_", " ").title())
            self._ac_emergency.set("⚠ EMERGENCY" if ac.isEmergency() else "")

    #Update the statistics that are displayed
    def update_metrics(self, stats: dict):
        self._m_max_delay.set(f"{max(stats.maxDelayTakeoff, stats.maxDelayLanding):.1f} min")
        self._m_avg_delay.set(f"{stats.calcAvgDelaySummary():.1f} min")
        self._m_avg_wait.set(f"{stats.calcAvgWaitSummary():.1f} min")
        self._m_landed.set(str(stats.totalLanding))
        self._m_departed.set(str(stats.totalTakeoff))

    #Refreshes the dropdown values after the runway list changes
    def sync_runway_dropdowns(self):
        self._rebuild_runway_widgets()


        # path = filedialog.asksaveasfilename(
        #     defaultextension=".csv",
        #     filetypes=[("CSV files", "*.csv")],
        #     title="Save Metrics",
        #     initialfile="airport_metrics.csv",
        # )
        # if not path:
        #     return
        # s = self.engine.stats
        # rows = [
        #     ["Metric", "Value"],
        #     ["Aircraft in System", s["in_system"]],
        #     ["In Holding",         s["holding"]],
        #     ["In Takeoff Queue",   s["takeoff_queue"]],
        #     ["Diversions",         s["diversions"]],
        #     ["Cancellations",      s["cancellations"]],
        #     ["Total Landed",       s["total_landed"]],
        #     ["Total Departed",     s["total_departed"]],
        #     ["Max Delay (min)",    s["max_delay"]],
        #     ["Avg Delay (min)",    s["avg_delay"]],
        #     ["Avg Wait (min)",     s["avg_wait"]],
        # ]
        # with open(path, "w", newline="") as fh:
        #     csv.writer(fh).writerows(rows)