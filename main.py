import time
from airport import Airport
import datetime
import tkinter as tk
from frontend.ui.dashboard import Dashboard
from frontend.ui.theme import BG_ROOT

def main():
<<<<<<< Updated upstream
<<<<<<< Updated upstream
    my_airport = Airport(15, 15, 2,datetime.datetime.now())
=======
=======
>>>>>>> Stashed changes
    root = tk.Tk()
    root.title("Airport Traffic Simulator")
    root.geometry("1200x750")
    root.minsize(960, 620)
    root.configure(bg=BG_ROOT)
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    Dashboard(root).grid(row=0, column=0, sticky="nsew")
    root.mainloop()

    my_airport = Airport(60, 60, 2,datetime.datetime.now())
    print()
>>>>>>> Stashed changes
    # The tick() method represents 1 minute of airport time.
    # To make 5 airport minutes pass in 1 real-life second we set the delay to 0.2 seconds (1 second / 5 ticks = 0.2)
    SECONDS_PER_TICK = 0.2 
    
    simulation_running = True
    minutes_passed = 0
    
    # main simulation loop
    while simulation_running:
        
        # Run the airport logic for this minute
        my_airport.tick()
        minutes_passed += 1
        
        # Print status to the terminal
        print(f"\n--- Simulation Time: {minutes_passed} minutes ---")
        print(f"Planes in Holding Pattern: {my_airport.landing_size}")
        print(f"Planes in Take-Off Queue: {my_airport.take_off_size}")
        
        # pause loop so we get the time-lapse effect
        time.sleep(SECONDS_PER_TICK)
        
        # end the simulation after 24 hours (1440 minutes) 
        if minutes_passed >= 1440:
            print("\n24-hour simulation complete!")
            my_airport.generateReport()
            simulation_running = False
