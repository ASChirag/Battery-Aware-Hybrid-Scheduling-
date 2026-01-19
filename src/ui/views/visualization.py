import customtkinter as ctk
from ..styles import Theme, Card
from ..dialogs import AddProcessDialog

class VisualizationView(ctk.CTkFrame):
    def __init__(self, master, scheduler_manager):
        super().__init__(master, fg_color="transparent")
        self.scheduler = scheduler_manager
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1) # Queue gets space
        
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.header = ctk.CTkLabel(self.header_frame, text="Scheduler Visualization", font=Theme.FONT_HEADER, anchor="w")
        self.header.pack(side="left")
        
        self.btn_add = ctk.CTkButton(self.header_frame, text="+ Add Process", width=120, 
                                     fg_color=Theme.COLOR_ACCENT, command=self.open_add_process)
        self.btn_add.pack(side="right", padx=10)
        
        self.algo_label = ctk.CTkLabel(self.header_frame, text="Current Algo: --", font=Theme.FONT_SUBHEADER, text_color=Theme.COLOR_ACCENT)
        self.algo_label.pack(side="right", padx=20)

        # Running Process Area
        self.running_card = Card(self, title="RUNNING PROCESS (CPU)")
        self.running_card.grid(row=1, column=0, padx=10, pady=10, sticky="new") # Top alignment
        
        # Content of Running Process
        self.lbl_running_pid = ctk.CTkLabel(self.running_card.content_frame, text="IDLE", font=("Segoe UI", 36, "bold"), text_color=Theme.COLOR_ACCENT)
        self.lbl_running_pid.pack(pady=10)
        self.lbl_running_details = ctk.CTkLabel(self.running_card.content_frame, text="Waiting for processes...", font=Theme.FONT_BODY)
        self.lbl_running_details.pack(pady=5)
        self.run_bar = ctk.CTkProgressBar(self.running_card.content_frame, progress_color=Theme.COLOR_ACCENT)
        self.run_bar.pack(fill="x", pady=15, padx=20)
        self.run_bar.set(0)
        
        # Ready Queue
        self.queue_card = Card(self, title="READY QUEUE")
        self.queue_card.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        
        self.queue_scroll = ctk.CTkScrollableFrame(self.queue_card.content_frame, fg_color="transparent")
        self.queue_scroll.pack(fill="both", expand=True)

        # Event Log
        self.log_card = Card(self, title="SYSTEM LOG")
        self.log_card.grid(row=3, column=0, padx=10, pady=10, sticky="nsew")
        self.grid_rowconfigure(3, weight=1)
        
        self.log_box = ctk.CTkTextbox(self.log_card.content_frame, font=("Consolas", 12), activate_scrollbars=True)
        self.log_box.pack(fill="both", expand=True)
        self.log_box.configure(state="disabled")

    def open_add_process(self):
        AddProcessDialog(self, self.on_process_added)
        
    def on_process_added(self, burst, prio):
        if hasattr(self.scheduler, 'inject_manual_process'):
             self.scheduler.inject_manual_process(burst, prio)
        elif hasattr(self.scheduler, 'scheduler1'): # Handle Wrapper
             self.scheduler.scheduler1.inject_manual_process(burst, prio)

    def update_view(self, state):
        # Update Banner
        self.algo_label.configure(text=f"Current Algo: {state['algorithm']}")

        # Update Running
        running = state["running"]
        if running:
            self.lbl_running_pid.configure(text=f"Process #{running['pid']}")
            
            # Progress bar based on remaining time (Approx: 1 - remaining/burst)
            # Note: if burst is 0 (shouldn't happen)
            progress = 0
            if running['burst_time'] > 0:
                progress = 1 - (running['remaining_time'] / running['burst_time'])
            self.run_bar.set(progress)
            
            txt = f"Burst: {running['burst_time']}s  |  Remaining: {running['remaining_time']}s"
            if state["algorithm"] == "Adaptive RR":
                txt += f"\nQuantum Used: {self.scheduler.current_quantum_usage}/{self.scheduler.time_quantum}"
            
            self.lbl_running_details.configure(text=txt)
        else:
            self.lbl_running_pid.configure(text="IDLE")
            self.lbl_running_details.configure(text="No process executing")
            self.run_bar.set(0)

        # Update Queue
        queue = state["queue"]
        
        # Naive refresh (clear all) - acceptable for < 20 items usually
        for w in self.queue_scroll.winfo_children():
            w.destroy()
        
        if not queue:
            ctk.CTkLabel(self.queue_scroll, text="Queue is empty", text_color="gray", font=("Segoe UI", 12, "italic")).pack(pady=20)
            
        for p in queue:
            self.create_process_item(p, state["algorithm"])
            
        # Update Log
        logs = state.get("logs", [])
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        # Show recent at top or bottom? Use a limited slice if list is huge
        for line in logs[-50:]: # Optimization: only show last 50
             self.log_box.insert("end", line + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
            
    def create_process_item(self, p, algo):
        # Mini card for process
        # Highlight manual processes with a different color (e.g., Dark Amber/Brown)
        bg_color = "#665500" if p.get('is_manual') else "#333333"
        f = ctk.CTkFrame(self.queue_scroll, fg_color=bg_color, corner_radius=6)
        f.pack(fill="x", pady=4, padx=5)
        
        # PID
        ctk.CTkLabel(f, text=f"P{p['pid']}", font=("Segoe UI", 14, "bold"), width=40).pack(side="left", padx=10)
        
        # Info
        info = f"Burst: {p['burst_time']}"
        if algo == "HRRN":
            info += f" | RR: {p['response_ratio']}"
        elif algo == "SJF":
            info += f" | Burst: {p['burst_time']}" # Redundant but consistent
            
        ctk.CTkLabel(f, text=info, font=("Segoe UI", 12)).pack(side="left", padx=10)

