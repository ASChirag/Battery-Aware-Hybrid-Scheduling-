import customtkinter as ctk
import tkinter as tk
from ..styles import Theme, Card

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, scheduler_manager):
        super().__init__(master, fg_color="transparent")
        self.scheduler = scheduler_manager
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1) # Graph area
        
        # Header
        self.header = ctk.CTkLabel(self, text="System Dashboard", font=Theme.FONT_HEADER, anchor="w")
        self.header.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="ew")

        # Battery Card
        self.card_battery = Card(self, title="Battery Power")
        self.card_battery.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        self.lbl_battery_val = ctk.CTkLabel(self.card_battery.content_frame, text="--%", font=("Segoe UI", 48, "bold"))
        self.lbl_battery_val.pack(pady=10)
        self.lbl_battery_status = ctk.CTkLabel(self.card_battery.content_frame, text="Status: Unknown", font=Theme.FONT_BODY)
        self.lbl_battery_status.pack()

        # Mode Card
        self.card_mode = Card(self, title="Scheduler Mode")
        self.card_mode.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        
        self.lbl_mode_val = ctk.CTkLabel(self.card_mode.content_frame, text="MODE --", font=("Segoe UI", 32, "bold"))
        self.lbl_mode_val.pack(pady=(10, 0))
        self.lbl_algo_val = ctk.CTkLabel(self.card_mode.content_frame, text="Algorithm: --", font=("Segoe UI", 18), text_color="gray")
        self.lbl_algo_val.pack(pady=(0, 10))
        
        # CPU Graph Card
        self.card_cpu = Card(self, title="Real-Time CPU Monitor")
        self.card_cpu.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        
        # Canvas for Graph
        self.canvas = tk.Canvas(self.card_cpu.content_frame, height=200, bg=Theme.COLOR_CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.cpu_history = [0] * 50 # Keep last 50 points
        
    def update_view(self, state):
        # Battery
        bat = state["battery"]
        self.lbl_battery_val.configure(text=f"{bat}%")
        
        col = Theme.COLOR_SUCCESS
        if bat < 20: col = Theme.COLOR_DANGER
        elif bat < 60: col = Theme.COLOR_WARNING
        self.lbl_battery_val.configure(text_color=col)
        
        # Mode
        self.lbl_mode_val.configure(text=state["mode"].upper())
        self.lbl_algo_val.configure(text=state["algorithm"])
        
        # CPU Graph
        cpu = state["cpu_real"]
        self.cpu_history.append(cpu)
        self.cpu_history.pop(0)
        self.draw_graph()
        
    def draw_graph(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        if w < 10: return
        
        # Draw grid lines
        self.canvas.create_line(0, h*0.5, w, h*0.5, fill="#3a3a3a", dash=(2, 4))
        
        # Plot lines
        points = []
        n = len(self.cpu_history)
        step = w / (n - 1)
        
        for i, val in enumerate(self.cpu_history):
            x = i * step
            # val is 0..100
            y = h - (val / 100 * h)
            points.append(x)
            points.append(y)
            
        if len(points) >= 4:
            self.canvas.create_line(points, fill=Theme.COLOR_ACCENT, width=2, smooth=True)
            # Fill area (optional, a bit tricky with plain create_polygon for smooth curves but ok for straight)
            # points_poly = [0, h] + points + [w, h]
            # self.canvas.create_polygon(points_poly, fill=Theme.COLOR_ACCENT, stipple="gray25", outline="") 
            # Stipple doesn't work well in all OS. Skip fill for now.
