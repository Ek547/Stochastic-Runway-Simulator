import tkinter as tk
from ui.dashboard import Dashboard
from ui.theme import BG_ROOT

def main():
    root = tk.Tk()
    root.title("Airport Traffic Simulator")
    root.geometry("1200x750")
    root.minsize(960, 620)
    root.configure(bg=BG_ROOT)
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    Dashboard(root).grid(row=0, column=0, sticky="nsew")
    root.mainloop()

if __name__ == "__main__":
    main()