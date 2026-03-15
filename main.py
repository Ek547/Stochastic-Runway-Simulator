import time
from airport import Airport
import datetime
import tkinter as tk
from frontend.ui.dashboard import Dashboard
from frontend.ui.theme import BG_ROOT

# Global variables to control the loop from outside the function
simulation_running = True
paused = False
minutes_passed = 0

#Toggles the pause state when 'p' is pressed on the keyboard.
def toggle_pause(event=None):
    global paused
    paused = not paused
    print(f"\n*** Simulation {'PAUSED' if paused else 'RESUMED'} ***")

#Function to setup and run the simulation
def run_simulation(my_airport, root, SECONDS_PER_TICK_MS):
    global simulation_running, minutes_passed, paused
    
    # main simulation loop
    if simulation_running:
        
        if not paused:
            # Run the airport logic for this minute
            my_airport.tick()
            minutes_passed += 1
            
            # Print status to the terminal
            print(f"\n--- Simulation Time: {minutes_passed} minutes ---")
            print(f"Planes in Holding Pattern: {my_airport.landing_size}")
            print(f"Planes in Take-Off Queue: {my_airport.take_off_size}")
            
            # end the simulation after 24 hours (1440 minutes) 
            if minutes_passed >= 1440:
                print("\n24-hour simulation complete!")
                my_airport.generateReport()
                try:
                    my_airport.generateCompareReport() 
                except AttributeError:
                    pass
                simulation_running = False
                for air in my_airport.holding_pattern:
                    print(air)
        
        if simulation_running:
            # pause loop so we get the time-lapse effect
            root.after(SECONDS_PER_TICK_MS, run_simulation, my_airport, root, SECONDS_PER_TICK_MS)

#Main function to setup UI for the simulation
def main():
    my_airport = Airport(15, 15, 2,datetime.datetime.now())

    root = tk.Tk()
    root.title("Airport Traffic Simulator")
    root.geometry("1200x750")
    root.minsize(960, 620)
    root.configure(bg=BG_ROOT)
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    Dashboard(root).grid(row=0, column=0, sticky="nsew")
    root.mainloop()


    # The tick() method represents 1 minute of airport time.
    # To make 5 airport minutes pass in 1 real-life second we set the delay to 0.2 seconds (1 second / 5 ticks = 0.2)
    SECONDS_PER_TICK = 0 
    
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
            for air in my_airport.holdingPattern:
                print(air)
if __name__ == "__main__":
    main()