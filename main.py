
import tkinter as tk
from frontend.ui.dashboard import Dashboard
from frontend.ui.theme import BG_ROOT

# Global variables to control the loop from outside the function
simulation_running = True
minutes_passed = 0





#Main function to setup UI for the simulation
def main():
    root = tk.Tk()
    root.title("Airport Traffic Simulator")
    root.geometry("1200x750")
    root.minsize(960, 620)
    root.configure(bg=BG_ROOT)
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    Dashboard(root).grid(row=0, column=0, sticky="nsew")

    # Bind the 'p' key to the Tkinter window to trigger the pause toggle
    
    SECONDS_PER_TICK_MS = 200 
    
    # Start the simulation loop
    root.mainloop()

#Call and run the main function
if __name__ == "__main__":
    main()
