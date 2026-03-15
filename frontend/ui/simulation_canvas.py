import math
import re
import os
import tkinter as tk
from PIL import Image, ImageTk
from frontend.ui.theme import *
from flight import Flight
from runway import Runway
from enums import RunwayStatus, EmergencyStatus, AircraftLocation




AIRCRAFT_R = 14
QUEUE_COLS = 24
RUNWAY_H   = 52
RUNWAY_PAD = 8

try:
    _LANCZOS = Image.Resampling.LANCZOS
    _BICUBIC = Image.Resampling.BICUBIC
except AttributeError:
    _LANCZOS = Image.LANCZOS
    _BICUBIC = Image.BICUBIC

#Generate and display the images of planes
class _PlaneImageCache:
    def __init__(self):
        self._cache: dict[int, object] = {}
        self._base_img = None
        self._base_size = 0
        self._loaded = False

    #Load the image from the assets folder
    def _ensure_loaded(self, size: int) -> bool:
        if self._loaded and self._base_size == size:
            return True
        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"frontend",
            "assets", "plane.png"
        )
        img = Image.open(path).convert("RGBA")
        w, h = img.size
        scale = (size * 2.2) / max(w, h)
        img = img.resize((max(16, int(w * scale)), max(16, int(h * scale))), _LANCZOS)
        img.putdata([
            (r, g, b, 0 if r >= 240 and g >= 240 and b >= 240 else a)
            for r, g, b, a in img.getdata()
        ])
        self._base_img, self._base_size, self._loaded = img, size, True
        self._cache.clear()
        return True

    #Returns the image of the plane
    def get(self, master: tk.Widget, heading_deg: float, size: int):
        if not self._ensure_loaded(size):
            return None
        key = int(round((90 - heading_deg) / 5) % 72) * 5
        if key not in self._cache:
            rotated = self._base_img.rotate(90 - heading_deg, _BICUBIC, expand=True)
            self._cache[key] = ImageTk.PhotoImage(rotated, master=master)
        return self._cache[key]

#Store the plane image
_plane_cache = _PlaneImageCache()


class SimulationCanvas(tk.Frame):

    def __init__(self, parent, engine=None, on_select=None, **kwargs):
        super().__init__(parent, bg=BG_SIM, **kwargs)
        self.engine    = engine
        self.on_select = on_select
        self._timer_var = tk.StringVar(value="00:00")
        self._selected: str | None = None
        self._item_to_cs: dict[int, str] = {}
        self._hold_angles: dict[str, float] = {}
        self._canvas: tk.Canvas | None = None
        self._build()

    #Build and display the airport simulation
    def _build(self):
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        #Display the timer
        top = tk.Frame(self, bg=BG_SIM)
        top.grid(row=0, column=0, sticky="ew", padx=PAD_LG, pady=(PAD_LG, 0))
        timer_f = tk.Frame(top, bg=BG_SIM)
        timer_f.pack(side="left")
        tk.Label(timer_f, text="Simulation Time", bg=BG_SIM, fg=TEXT_SECONDARY, font=FONT_SMALL).pack(anchor="w")
        tk.Label(timer_f, textvariable=self._timer_var, bg=BG_SIM, fg=TEXT_PRIMARY, font=FONT_TIMER).pack(anchor="w")

        #Create the airport frame
        canvas_wrapper = tk.Frame(self, bg=BG_GRASS)
        canvas_wrapper.grid(row=1, column=0, sticky="nsew", padx=PAD_LG, pady=PAD_SM)
        canvas_wrapper.rowconfigure(0, weight=1)
        canvas_wrapper.columnconfigure(0, weight=1)

        #Create the airport canvas
        self._canvas = tk.Canvas(canvas_wrapper, bg=BG_GRASS, highlightthickness=0, cursor="hand2")
        self._canvas.grid(row=0, column=0, sticky="nsew")
        sb = tk.Scrollbar(canvas_wrapper, orient="vertical", command=self._canvas.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self._canvas.configure(yscrollcommand=sb.set)
        self._canvas.bind("<Configure>", lambda e: self._redraw_static())
        self._canvas.bind("<Button-1>", self._on_click)
        self._canvas.bind_all("<MouseWheel>", lambda e: self._canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    #Generate the runway layout
    def _layout(self):
        c = self._canvas
        W, H = c.winfo_width(), c.winfo_height() #Get the width and height of the canvas
        if W < 10:
            return None

        runways = self.engine.runways if self.engine else []
        hx1, hy1, hx2, hy2 = W // 2, 4, W - 4, 94  #FIgures for the holding patterb

        y = hy2 + 8
        rwy_zones, rwy_label_y = {}, {}
        for i, rwy in enumerate(runways):
            rwy_zones[rwy.number] = (0, y + 18, W, y + 18 + RUNWAY_H)
            rwy_label_y[rwy.number] = y
            y += 18 + RUNWAY_H + RUNWAY_PAD

        qy1 = y + 18

        #Get the number of rows required for the takeoff queue
        num_queued = len(self.engine.takeOffQueue) if self.engine else 0
        rows = max(1, (num_queued + QUEUE_COLS - 1) // QUEUE_COLS)
        queue_h = 30 + (rows * 40)
        
        box_y2 = qy1 + queue_h
        scroll_y2 = max(box_y2, H - 6)

        qy2 = max(qy1 + 70, H - 6)
        try:
            c.configure(scrollregion=(0, 0, W, scroll_y2 + 6))
        except Exception:
            pass

        return {
            "W": W, "H": H,
            "hold": (hx1, hy1, hx2, hy2),
            "runways": rwy_zones,
            "queue": (0, qy1, W - 4, box_y2),
            "rwy_label_y": rwy_label_y,
        }

    #Redraw the airport 
    def _redraw_static(self):
        c = self._canvas
        if not c:
            return
        c.delete("static")
        L = self._layout()
        if not L:
            return
        self._last_qy2 = L["queue"][3]

        W = L["W"]
        runways = self.engine.runways if self.engine else []

        #Display the outline of the holding pattern
        hx1, hy1, hx2, hy2 = L["hold"]
        c.create_text(hx1 + 4, hy1 + 2, text="Holding Pattern", font=FONT_HEADING, fill="#000000", anchor="nw", tags="static")
        self._dashed_rect(hx1, hy1 + 26, hx2, hy2)

        #Draw each of the runways
        for rwy in runways:
            yl = L["rwy_label_y"][rwy.number]
            rx1, ry1, rx2, ry2 = L["runways"][rwy.number]
            mid_y = (ry1 + ry2) // 2

            #Add the runways status and mode to the runway
            mode_text = rwy.mode.value
            if rwy.status != RunwayStatus.AVAILABLE:
                mode_text += f"  [{rwy.status.value}]"
            c.create_text(4, yl + 2, text=rwy.number, font=FONT_HEADING, fill="#000000", anchor="nw", tags="static")
            c.create_text(W - 4, yl + 2, text=mode_text, font=FONT_SMALL, fill="#000000", anchor="ne", tags="static")
            c.create_rectangle(0, ry1, W, ry2, fill=BG_RUNWAY_SURFACE, outline="", tags="static")

            #Add the runway number and bearing
            m = re.search(r"\d+", str(rwy.number))
            n = int(m.group()) if m else 30
            deg1 = (n * 10) % 360 if n <= 36 else n % 360
            deg2 = (deg1 + 180) % 360
            c.create_text(10, mid_y, text=f"{deg1:03d}", font=FONT_HEADING, fill="#000000", anchor="w", tags="static")
            c.create_text(rx2 - 36, mid_y, text=f"{deg2:03d}", font=FONT_HEADING, fill="#000000", anchor="e", tags="static")
            c.create_line(W // 2, ry1, W // 2, ry2, fill=DIVIDER, width=2, tags="static")

            #Add a dot to show the in use runways
            dot = ACCENT_GREEN if rwy.isAvailable() and rwy.status == RunwayStatus.AVAILABLE else (ACCENT_ORANGE if rwy.isAvailable() == False else ACCENT_RED)
            c.create_oval(rx2 - 30, mid_y - 5, rx2 - 20, mid_y + 5, fill=dot, outline="", tags="static")

        #Draw the outline of the take off queue
        qx1, qy1, qx2, qy2 = L["queue"]
        c.create_text(4, qy1 - 20, text="Take Off Queue", font=FONT_HEADING, fill="#000000", anchor="nw", tags="static")
        self._dashed_rect(qx1, qy1 + 8, qx2, qy2)

    #Draws a rectangle with the specified coordinates
    def _dashed_rect(self, x1, y1, x2, y2):
        self._canvas.create_rectangle(x1, y1, x2, y2, outline=DIVIDER, width=1, dash=(6, 4), fill="", tags="static")

    #Animate and update the airport
    def animate_frame(self, dt: float):
        c = self._canvas
        if not c or not self.engine:
            return
        c.delete("aircraft")
        self._item_to_cs.clear()

        L = self._layout()
        if not L:
            return
        
        if getattr(self, '_last_qy2', 0) != L["queue"][3]:
            self._redraw_static()

        #Values for the holding pattern
        W = L["W"]
        hx1, hy1, hx2, hy2 = L["hold"]
        hold_cx = (hx1 + hx2) // 2
        hold_cy = (hy1 + 18 + hy2) // 2
        hold_rx = (hx2 - hx1) // 2 - AIRCRAFT_R - 4
        hold_ry = (hy2 - hy1 - 18) // 2 - AIRCRAFT_R - 2

        acs = list(self.engine.store.arrivals + self.engine.store.departures) #Get all the planes
        holding = self.engine.holdingPattern  #Get all the planes in the holding pattern
        n = max(1, len(holding))

        for i, ac in enumerate(holding):
            if ac.ident not in self._hold_angles:
                self._hold_angles[ac.ident] = (2 * math.pi / n) * i
            self._hold_angles[ac.ident] += (0.6 if ac.status != EmergencyStatus.NONE else 0.25) * dt
            angle = self._hold_angles[ac.ident]  #Calculate the angle so the planes turn in a circle
            self._draw_ac(ac,
                          hold_cx + hold_rx * math.cos(angle),
                          hold_cy + hold_ry * math.sin(angle),
                          heading=270 + math.degrees(angle))  #Draw the planes in the holding pattern

        qx1, qy1, qx2, qy2 = L["queue"]
        queued = self.engine.takeOffQueue  #Get all the planes in the takeoff queue

        for ac in acs:
            #Draw any plane that is currently landing on a runway
            if ac.location == AircraftLocation.LANDING and ac.assigned_runway in L["runways"]:
                rx1, ry1, rx2, ry2 = L["runways"][ac.assigned_runway]
                progress = min(1.0, (ac.state_timer * 95)/ (ac.use_time))
                #self._draw_ac(ac, rx2 - 20 - (rx2 - 60) * (1 - progress),(ry1 + ry2) // 2, heading=0)
                self._draw_ac(ac, rx2 - 60 - (rx2 - rx1 - 150) * progress,(ry1 + ry2) // 2, heading=0)  

            #Draw any plane that is currently taking off from a runway
            elif ac.location == AircraftLocation.TAKING_OFF and ac.assigned_runway in L["runways"]:
                rx1, ry1, rx2, ry2 = L["runways"][ac.assigned_runway]
                progress = min(1.0, ac.state_timer*100 / ac.use_time)
                self._draw_ac(ac, rx1 + 60 + (rx2 - rx1 -150) * progress,
                              (ry1 + ry2) // 2, heading=180)

        #Draw all the planes in the take off queue
        for i, ac in enumerate(queued):
            col, row = i % QUEUE_COLS, i // QUEUE_COLS
            cx = qx1 + AIRCRAFT_R + 12 + col * (AIRCRAFT_R * 2 + 8)
            cy = qy1 + AIRCRAFT_R + 18 + row * (AIRCRAFT_R * 2 + 10)
            if cy + AIRCRAFT_R + 4 < qy2:
                self._draw_ac(ac, cx, cy, heading=0)

        for cs in list(self._hold_angles):
            if cs not in {a.ident for a in acs}:
                del self._hold_angles[cs]

    #Draws a plane to the canvas
    def _draw_ac(self, ac: Flight, cx: float, cy: float, heading: float = 0):
        c = self._canvas
        sel = (ac.ident == self._selected)  #Check if the plane has been clicked on
        bind_ids = [c.create_image(cx, cy, image=_plane_cache.get(c, heading, AIRCRAFT_R), tags="aircraft")]

        if sel:  #Draw a blue circle around a selected plane
            r = AIRCRAFT_R + 2
            bind_ids.append(c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=ACCENT_BLUE, width=2, tags="aircraft"))
        
        col = "#000000" if ac.status == EmergencyStatus.NONE else"#FF0000"
        bind_ids.append(c.create_text(cx, cy + AIRCRAFT_R, text=ac.ident, font=FONT_TINY, fill=col, anchor="n", tags="aircraft"))

        for item_id in bind_ids:
            c.tag_bind(item_id, "<Button-1>", lambda e, cs=ac.ident: self._select(cs))
            self._item_to_cs[item_id] = ac.ident

    #Get the plane that corresponds to a given id
    def _select(self, ident: str):
        self._selected = None if self._selected == ident else ident
        ac = self.engine.store.get(self._selected) if self._selected and self.engine else None
        if self.on_select:
            self.on_select(ac)

    #Find the item that has been clicked on
    def _on_click(self, event):
        items = self._canvas.find_overlapping(event.x - 2, event.y - 2, event.x + 2, event.y + 2)
        if not any(i in self._item_to_cs for i in items):
            self._selected = None
            if self.on_select:
                self.on_select(None)

    #Add a new time to the timer
    def set_time(self, mm: int, ss: int):
        self._timer_var.set(f"{mm:02d}:{ss:02d}")

    #Redraw the airport 
    def refresh_static(self):
        self._redraw_static()
