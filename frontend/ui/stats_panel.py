                                        
import tkinter as tk
from frontend.ui.theme import *

class StatsPanel(tk.Frame):
    STATS = [
        ("Aircraft in System", ACCENT_BLUE),
        ("In Holding",         ACCENT_ORANGE),
        ("In Takeoff Queue",   ACCENT_GREEN),
        ("Diversions",         ACCENT_RED),
        ("Cancellations",      TEXT_SECONDARY),
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_ROOT, **kwargs)
        self._vars: dict[str, tk.StringVar] = {}
        self._build()

    #Creates the stats panel
    def _build(self):
        for col, (label, color) in enumerate(self.STATS):
            self.columnconfigure(col, weight=1)
            self._make_card(col, label, color)

    #Create the panel to display the statistics in
    def _make_card(self, col, label, accent):
        var = tk.StringVar(value="0")
        self._vars[label] = var
        card = tk.Frame(self, bg=DIVIDER, padx=1, pady=1)
        card.grid(row=0, column=col, sticky="nsew", padx=4, pady=6)
        inner = tk.Frame(card, bg=BG_CARD, padx=CARD_PAD_X, pady=CARD_PAD_Y)
        inner.pack(fill="both", expand=True)
        tk.Frame(inner, bg=accent, height=3).pack(fill="x", pady=(0, 6))
        tk.Label(inner, textvariable=var, bg=BG_CARD, fg=TEXT_PRIMARY, font=FONT_STAT, anchor="w").pack(anchor="w")
        tk.Label(inner, text=label, bg=BG_CARD, fg=TEXT_SECONDARY, font=FONT_SMALL, anchor="w").pack(anchor="w")

    #Update the value of the statistics displayed by the panel
    def update_stats(self, stats: dict):
        mapping = {
            "Aircraft in System": stats.planes_in_system,
            "In Holding":         stats.numHolding,
            "In Takeoff Queue":   stats.numTakeoff,
            "Diversions":         stats.diverted,
            "Cancellations":      stats.cancelled,
        }
        for label, val in mapping.items():
            if label in self._vars:
                self._vars[label].set(str(val))
