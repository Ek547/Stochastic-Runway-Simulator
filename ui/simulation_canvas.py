import math
import re
import os
import tkinter as tk
from ui.theme import *
from simulation.models import Aircraft, AircraftState, Runway

AIRCRAFT_R = 14
QUEUE_COLS = 6
RUNWAY_H   = 52
RUNWAY_PAD = 8

                                                          
def _plane_image_path():
    candidates = []
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base = os.path.dirname(os.path.dirname(script_dir))
    candidates.append(os.path.join(base, "assets", "plane.png"))
    candidates.append(os.path.join(os.getcwd(), "assets", "plane.png"))
    candidates.append(os.path.join(os.getcwd(), "..", "assets", "plane.png"))
    for p in candidates:
        if os.path.isfile(p):
            return p
    return candidates[0]


def _create_fallback_plane_image(size: int):
    """Create a simple plane silhouette when the asset file can't be loaded (e.g. AVIF not supported)."""
    try:
        from PIL import Image, ImageDraw
        s = max(32, size * 2)
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx, cy = s // 2, s // 2
                                                                         
        pts = [(cx + cx*0.7, cy), (cx + cx*0.2, cy), (cx - cx*0.25, cy - cy*0.55),
               (cx - cx*0.7, cy), (cx - cx*0.25, cy + cy*0.55), (cx + cx*0.2, cy)]
        draw.polygon(pts, fill=(80, 90, 100, 255), outline=(50, 60, 70, 255))
        return img
    except Exception:
        return None


class _PlaneImageCache:
    """Caches plane PhotoImages. Uses PIL for rotation if available, else tkinter-only (no rotation)."""

    def __init__(self):
        self._cache: dict[int, object] = {}
        self._base_img = None
        self._base_size: int = 0
        self._loaded = False
        self._use_pil: bool | None = None                                                  
        self._simple_photo: object = None                                                  

    def _ensure_loaded(self, size: int, master: tk.Widget) -> bool:
        if self._loaded and self._base_size == size:
            return True
        path = _plane_image_path()
        if not os.path.isfile(path):
            return False

                                                                                             
        if self._use_pil is not False:
            try:
                from PIL import Image
                try:
                    img = Image.open(path).convert("RGBA")
                    w, h = img.size
                    scale = (size * 2.2) / max(w, h)
                    new_w = max(16, int(w * scale))
                    new_h = max(16, int(h * scale))
                    try:
                        resample = Image.Resampling.LANCZOS
                    except AttributeError:
                        resample = Image.LANCZOS
                    img = img.resize((new_w, new_h), resample)
                                                                               
                                                                                
                                                                                 
                    try:
                        if img.mode != "RGBA":
                            img = img.convert("RGBA")
                        datas = img.getdata()
                        new_data = []
                        for item in datas:
                            r, g, b, a = item
                                                                              
                            if r >= 240 and g >= 240 and b >= 240:
                                new_data.append((r, g, b, 0))
                            else:
                                new_data.append((r, g, b, a))
                        img.putdata(new_data)
                    except Exception:
                                                                             
                        pass
                except Exception:
                                                                                             
                    img = _create_fallback_plane_image(size)
                    if img is None:
                        raise
                self._base_img = img
                self._base_size = size
                self._loaded = True
                self._use_pil = True
                self._cache.clear()
                return True
            except ImportError:
                self._use_pil = False
            except Exception:
                self._use_pil = False

                                                                                           
        if self._use_pil is False:
            try:
                photo = tk.PhotoImage(file=path, master=master)
                                                                    
                factor = max(1, 1024 // (size * 2))
                self._simple_photo = photo.subsample(factor, factor)
                self._base_size = size
                self._loaded = True
                return True
            except Exception:
                pass
        return False

    def get(self, master: tk.Widget, heading_deg: float, size: int):
        """Return PhotoImage for given heading."""
        path = _plane_image_path()
        if not os.path.isfile(path):
            return None
        if not self._ensure_loaded(size, master):
            return None

        if self._use_pil:
            key = int(round((90 - heading_deg) / 5) % 72) * 5
            if key not in self._cache:
                try:
                    from PIL import Image, ImageTk
                    try:
                        resample = Image.Resampling.BICUBIC
                    except AttributeError:
                        resample = Image.BICUBIC
                    rot = 90 - heading_deg
                    rotated = self._base_img.rotate(rot, resample, expand=True)
                                                                                 
                    self._cache[key] = ImageTk.PhotoImage(rotated, master=master)
                except Exception:
                    return None
            return self._cache[key]
        else:
            return self._simple_photo


_plane_cache = _PlaneImageCache()


def _plane_shape(cx, cy, r, heading_deg=0):
    """Fallback polygon when image unavailable."""
    raw = [(1.0, 0.0), (0.3, 0.0), (-0.25, -0.55), (-0.95, 0.0), (-0.25, 0.55), (0.3, 0.0)]
    rad = math.radians(heading_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return [(cx + r * (x * cos_a - y * sin_a), cy + r * (x * sin_a + y * cos_a)) for x, y in raw]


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
        self._use_image = os.path.isfile(_plane_image_path())                                      
        self._build()

    def _build(self):
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        top = tk.Frame(self, bg=BG_SIM)
        top.grid(row=0, column=0, sticky="ew", padx=PAD_LG, pady=(PAD_LG, 0))

        timer_f = tk.Frame(top, bg=BG_SIM)
        timer_f.pack(side="left")
        tk.Label(timer_f, text="Simulation Time", bg=BG_SIM,
                 fg=TEXT_SECONDARY, font=FONT_SMALL).pack(anchor="w")
        tk.Label(timer_f, textvariable=self._timer_var, bg=BG_SIM,
                 fg=TEXT_PRIMARY, font=FONT_TIMER).pack(anchor="w")

                                                                   
        canvas_wrapper = tk.Frame(self, bg=BG_GRASS)
        canvas_wrapper.grid(row=1, column=0, sticky="nsew", padx=PAD_LG, pady=PAD_SM)
        canvas_wrapper.rowconfigure(0, weight=1)
        canvas_wrapper.columnconfigure(0, weight=1)

        self._canvas = tk.Canvas(canvas_wrapper, bg=BG_GRASS, highlightthickness=0, cursor="hand2")
        self._canvas.grid(row=0, column=0, sticky="nsew")
        sb = tk.Scrollbar(canvas_wrapper, orient="vertical", command=self._canvas.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self._canvas.configure(yscrollcommand=sb.set)

                                                      
        self._canvas.bind("<Configure>", lambda e: self._on_canvas_configure())
        self._canvas.bind("<Button-1>",  self._on_click)
                            
        def _wheel(e):
            self._canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        self._canvas.bind_all("<MouseWheel>", _wheel)

    def _on_canvas_configure(self):
                                                                                  
        self._redraw_static()

                                                                                 

    def _layout(self):
        c = self._canvas
        W = c.winfo_width()
        H = c.winfo_height()
        if W < 10:
            return None

        runways = self.engine.runways if self.engine else []

                                      
        hx1, hy1 = W // 2, 4
        hx2, hy2 = W - 4, 94

                                          
        y = hy2 + 8
        rwy_zones = {}
        for rwy in runways:
            rwy_zones[rwy.name] = (0, y + 18, W, y + 18 + RUNWAY_H)
            y += 18 + RUNWAY_H + RUNWAY_PAD

                    
        qy1 = y + 18
        qy2 = max(qy1 + 70, H - 6)

        required_h = qy2 + 6
                                                                            
        try:
            c.configure(scrollregion=(0, 0, W, required_h))
        except Exception:
            pass

        return {
            "W": W, "H": H,
            "hold": (hx1, hy1, hx2, hy2),
            "runways": rwy_zones,
            "queue": (0, qy1, W - 4, qy2),
            "rwy_label_y": {
                rwy.name: (hy2 + 8 + i * (18 + RUNWAY_H + RUNWAY_PAD))
                for i, rwy in enumerate(runways)
            },
        }

                                                                                 

    def _redraw_static(self):
        c = self._canvas
        if not c:
            return
                                                       
        c.delete("static")
        L = self._layout()
        if not L:
            return

        W = L["W"]
        runways = self.engine.runways if self.engine else []



                      
        hx1, hy1, hx2, hy2 = L["hold"]
        c.create_text(hx1 + 4, hy1 + 2, text="Holding Pattern",
                  font=FONT_HEADING, fill="#000000", anchor="nw", tags="static")
                                                                                          
        self._dashed_rect(hx1, hy1 + 26, hx2, hy2)

                 
        for rwy in runways:
            yl = L["rwy_label_y"][rwy.name]
            rx1, ry1, rx2, ry2 = L["runways"][rwy.name]

            c.create_text(4, yl + 2, text=rwy.name, font=FONT_HEADING,
                          fill="#000000", anchor="nw", tags="static")
            mode_text = rwy.mode.value
            if rwy.status.value != "Available":
                mode_text += f"  [{rwy.status.value}]"
            c.create_text(W - 4, yl + 2, text=mode_text, font=FONT_SMALL,
                          fill="#000000", anchor="ne", tags="static")

                   
            c.create_rectangle(0, ry1, W, ry2, fill=BG_RUNWAY_SURFACE, outline="", tags="static")
                                                                       
            m = re.search(r"\d+", rwy.name)
            if m:
                n = int(m.group())
                                                                              
                if n <= 36:
                    deg1 = (n * 10) % 360
                else:
                    deg1 = n % 360
            else:
                deg1 = 300
            deg2 = (deg1 + 180) % 360
            c.create_text(10, (ry1 + ry2) // 2, text=f"{deg1:03d}",
                          font=FONT_HEADING, fill="#000000", anchor="w", tags="static")
                                                                                             
            c.create_text(rx2 - 36, (ry1 + ry2) // 2, text=f"{deg2:03d}",
                          font=FONT_HEADING, fill="#000000", anchor="e", tags="static")
            c.create_line(W // 2, ry1, W // 2, ry2, fill=DIVIDER, width=2, tags="static")

                                                                  
            dot = ACCENT_GREEN if rwy.is_available else (ACCENT_ORANGE if rwy.occupied_by else ACCENT_RED)
            c.create_oval(rx2 - 30, (ry1 + ry2) // 2 - 5, rx2 - 20,
                          (ry1 + ry2) // 2 + 5,
                          fill=dot, outline="", tags="static")

                    
        qx1, qy1, qx2, qy2 = L["queue"]
                                                                                     
        c.create_text(4, qy1 - 20, text="Take Off Queue", font=FONT_HEADING,
              fill="#000000", anchor="nw", tags="static")
        self._dashed_rect(qx1, qy1 + 8, qx2, qy2)

    def _dashed_rect(self, x1, y1, x2, y2):
        self._canvas.create_rectangle(x1, y1, x2, y2,
                                     outline=DIVIDER, width=1, dash=(6, 4),
                                     fill="", tags="static")

                                                                                 

    def animate_frame(self, dt: float):
        c = self._canvas
        if not c or not self.engine:
            return
        c.delete("aircraft")
        self._item_to_cs.clear()

        L = self._layout()
        if not L:
            return

        W = L["W"]
        hx1, hy1, hx2, hy2 = L["hold"]
        hold_cx = (hx1 + hx2) // 2
        hold_cy = (hy1 + 18 + hy2) // 2
        hold_rx = (hx2 - hx1) // 2 - AIRCRAFT_R - 4
        hold_ry = (hy2 - hy1 - 18) // 2 - AIRCRAFT_R - 2

        acs = list(self.engine.aircraft.values())

                        
        holding = [a for a in acs if a.state == AircraftState.HOLDING]
        n = max(1, len(holding))
        for i, ac in enumerate(holding):
            if ac.callsign not in self._hold_angles:
                self._hold_angles[ac.callsign] = (2 * math.pi / n) * i
            speed = 0.6 if ac.is_emergency else 0.25
            self._hold_angles[ac.callsign] += speed * dt
            angle = self._hold_angles[ac.callsign]
            cx = hold_cx + hold_rx * math.cos(angle)
            cy = hold_cy + hold_ry * math.sin(angle)
            heading = 90 + math.degrees(angle)                                            
            self._draw_ac(ac, cx, cy, heading)

                                                   
        for ac in acs:
            if ac.state == AircraftState.LANDING and ac.assigned_runway in L["runways"]:
                _, ry1, rx2, ry2 = L["runways"][ac.assigned_runway]
                progress = min(1.0, ac.state_timer / 20.0)
                cx = rx2 - 20 - (rx2 - 60) * (1 - progress)
                cy = (ry1 + ry2) // 2
                self._draw_ac(ac, cx, cy, heading=180)             

                                         
        for ac in acs:
            if ac.state == AircraftState.TAKING_OFF and ac.assigned_runway in L["runways"]:
                rx1, ry1, rx2, ry2 = L["runways"][ac.assigned_runway]
                progress = min(1.0, ac.state_timer / 18.0)
                cx = rx1 + 20 + (rx2 - rx1 - 40) * progress
                cy = (ry1 + ry2) // 2
                self._draw_ac(ac, cx, cy, heading=0)              

                             
        queued = [a for a in acs if a.state == AircraftState.TAKEOFF_Q]
        qx1, qy1, qx2, qy2 = L["queue"]
        for i, ac in enumerate(queued):
            col = i % QUEUE_COLS
            row = i // QUEUE_COLS
            cx = qx1 + AIRCRAFT_R + 12 + col * (AIRCRAFT_R * 2 + 8)
                                                                                       
            cy = qy1 + AIRCRAFT_R + 18 + row * (AIRCRAFT_R * 2 + 10)
                                                                         
            if cy + AIRCRAFT_R + 4 < qy2:
                self._draw_ac(ac, cx, cy, heading=0)                         

                                    
        active_cs = {a.callsign for a in acs}
        for cs in list(self._hold_angles.keys()):
            if cs not in active_cs:
                del self._hold_angles[cs]

    def _draw_ac(self, ac: Aircraft, cx: float, cy: float, heading: float = 0):
        c = self._canvas
        sel = (ac.callsign == self._selected)
        label_offset = AIRCRAFT_R + 10
        bind_ids = []

        photo = _plane_cache.get(c, heading, AIRCRAFT_R) if self._use_image else None
        if photo:
            bind_ids.append(c.create_image(cx, cy, image=photo, tags="aircraft"))
            if sel:
                bind_ids.append(c.create_oval(
                    cx - AIRCRAFT_R - 2, cy - AIRCRAFT_R - 2,
                    cx + AIRCRAFT_R + 2, cy + AIRCRAFT_R + 2,
                    outline=ACCENT_BLUE, width=2, tags="aircraft"))
        else:
            pts = _plane_shape(cx, cy, AIRCRAFT_R, heading)
            flat = [v for pt in pts for v in pt]
            bind_ids.append(c.create_polygon(
                flat, fill=ac.colour,
                outline=ACCENT_BLUE if sel else "", width=2 if sel else 0,
                tags="aircraft"))

        bind_ids.append(c.create_text(cx, cy + label_offset, text=ac.callsign,
                          font=FONT_TINY, fill="#000000",
                          anchor="n", tags="aircraft"))
        for item_id in bind_ids:
            c.tag_bind(item_id, "<Button-1>",
                       lambda e, cs=ac.callsign: self._select(cs))
            self._item_to_cs[item_id] = ac.callsign

    def _select(self, callsign: str):
        if self._selected == callsign:
            self._selected = None
            if self.on_select:
                self.on_select(None)
        else:
            self._selected = callsign
            ac = self.engine.aircraft.get(callsign) if self.engine else None
            if self.on_select:
                self.on_select(ac)

    def _on_click(self, event):
        items = self._canvas.find_overlapping(event.x - 2, event.y - 2,
                                               event.x + 2, event.y + 2)
        if not any(i in self._item_to_cs for i in items):
            self._selected = None
            if self.on_select:
                self.on_select(None)

                                                                                 

    def set_time(self, mm: int, ss: int):
        self._timer_var.set(f"{mm:02d}:{ss:02d}")

    def refresh_static(self):
        self._redraw_static()
