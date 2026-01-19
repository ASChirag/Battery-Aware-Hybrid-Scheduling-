import customtkinter as ctk

class AboutView(ctk.CTkFrame):
    def __init__(self, master, scheduler_manager):
        super().__init__(master)
        
        ctk.CTkLabel(self, text="About This Simulator", font=("Roboto", 20, "bold")).pack(pady=20)
        
        desc = """
        Battery-Aware Hybrid CPU Scheduling Simulator
        
        This application demonstrates how Operating System scheduling 
        decisions can be adapted based on system power state.
        
        Algorithms:
        1. Mode 1 (Battery >= 60%): HRRN (Highest Response Ratio Next)
           - Good for fair response time without preemption.
           
        2. Mode 2 (20% <= Battery < 60%): Adaptive Round Robin
           - Balanced performance with dynamic time quantum.
           
        3. Mode 3 (Battery < 20%): SJF (Shortest Job First)
           - Minimizes waiting time and system overhead to save power.
           
        Note: This is a user-space simulation using real system metrics.
        The actual Process Scheduling of this PC is managed by the Windows Kernel.
        """
        
        lbl = ctk.CTkLabel(self, text=desc, justify="left", font=("Roboto", 14))
        lbl.pack(padx=20, pady=10)
        
    def update_view(self, state):
        pass
