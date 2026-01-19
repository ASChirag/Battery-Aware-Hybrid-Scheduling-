import customtkinter as ctk
from ..styles import Theme, Card

class ComparisonView(ctk.CTkFrame):
    def __init__(self, master, dual_manager):
        super().__init__(master, fg_color="transparent")
        self.manager = dual_manager
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0) # Header
        self.grid_rowconfigure(1, weight=0) # Summary Scores
        self.grid_rowconfigure(2, weight=1) # Visualizers
        
        # Header
        ctk.CTkLabel(self, text="Performance Comparison", font=Theme.FONT_HEADER).grid(row=0, column=0, columnspan=2, pady=10)
        
        # Metrics / Report Card Area
        self.report_frame = ctk.CTkFrame(self, fg_color=Theme.COLOR_CARD)
        self.report_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        self.create_metric_row(self.report_frame)
        
        # Left: Standard RR
        self.left_frame = Card(self, title="Standard Round Robin")
        self.left_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        
        self.lbl_std_status = ctk.CTkLabel(self.left_frame.content_frame, text="Running...", font=Theme.FONT_SUBHEADER)
        self.lbl_std_status.pack(pady=5)
        self.std_queue = ctk.CTkScrollableFrame(self.left_frame.content_frame, height=200)
        self.std_queue.pack(fill="both", expand=True)

        # Right: Hybrid Smart Scheduler
        self.right_frame = Card(self, title="Hybrid Battery-Aware")
        self.right_frame.grid(row=2, column=1, padx=10, pady=10, sticky="nsew")
        
        self.lbl_hyb_status = ctk.CTkLabel(self.right_frame.content_frame, text="Running...", font=Theme.FONT_SUBHEADER)
        self.lbl_hyb_status.pack(pady=5)
        self.hyb_queue = ctk.CTkScrollableFrame(self.right_frame.content_frame, height=200)
        self.hyb_queue.pack(fill="both", expand=True)

    def create_metric_row(self, parent):
        # Columns: Metric | Standard | Hybrid | Improvement
        headers = ["Metric", "Standard (RR)", "Hybrid (Yours)", "Improvement"]
        for i, h in enumerate(headers):
             ctk.CTkLabel(parent, text=h, font=("Segoe UI", 14, "bold"), width=150).grid(row=0, column=i, padx=5, pady=5)
             
        self.metrics_labels = {}
        rows = ["Total Time (Simulated)", "Avg Wait Time", "Context Switches", "Energy Impact"]
        
        for idx, key in enumerate(rows, 1):
             ctk.CTkLabel(parent, text=key, anchor="w").grid(row=idx, column=0, padx=10, pady=2)
             
             l_std = ctk.CTkLabel(parent, text="-")
             l_std.grid(row=idx, column=1)
             
             l_hyb = ctk.CTkLabel(parent, text="-")
             l_hyb.grid(row=idx, column=2)
             
             l_imp = ctk.CTkLabel(parent, text="-", text_color=Theme.COLOR_ACCENT)
             l_imp.grid(row=idx, column=3)
             
             self.metrics_labels[key] = (l_std, l_hyb, l_imp)

    def update_view(self, dual_state):
        std_state = dual_state["standard"]
        hyb_state = dual_state["hybrid"]
        
        self.update_scheduler_list(self.std_queue, std_state, "Standard")
        self.update_scheduler_list(self.hyb_queue, hyb_state, "Hybrid")
        
        self.update_metrics(std_state["metrics"], hyb_state["metrics"])

    def update_scheduler_list(self, container, state, name):
        # Show Current + Queue
        for w in container.winfo_children(): w.destroy()
        
        run = state["running"]
        if run:
            ctk.CTkLabel(container, text=f"RUNNING: P{run['pid']} (Rem: {run['remaining_time']})", text_color=Theme.COLOR_SUCCESS).pack()
        else:
             ctk.CTkLabel(container, text="IDLE").pack()
             
        for p in state["queue"]:
             ctk.CTkLabel(container, text=f"P{p['pid']} ({p['remaining_time']}s)").pack()

    def update_metrics(self, std, hyb):
        # Helper to calc % diff
        def diff(val_std, val_hyb, inverse=True):
            if val_std == 0: return "0%"
            d = ((val_std - val_hyb) / val_std) * 100
            # If inverse is True (e.g. Wait Time), usually lower is better. 
            # If val_hyb < val_std, that's positive improvement.
            # d is positive if std > hyb.
            sign = "+" if d > 0 else ""
            return f"{sign}{d:.1f}%"

        # Total Time (Approx using cpu_time)
        self.set_row("Total Time (Simulated)", f"{std['cpu_time']}s", f"{hyb['cpu_time']}s", diff(std['cpu_time'], hyb['cpu_time'])) # Logic here is tricky since sim time is same usually
        
        # Avg Wait
        avg_wait_std = std["total_waiting_time"] / max(1, std["processes_completed"])
        avg_wait_hyb = hyb["total_waiting_time"] / max(1, hyb["processes_completed"])
        self.set_row("Avg Wait Time", f"{avg_wait_std:.1f}s", f"{avg_wait_hyb:.1f}s", diff(avg_wait_std, avg_wait_hyb))
        
        # Context Switches
        self.set_row("Context Switches", f"{std['context_switches']}", f"{hyb['context_switches']}", diff(std['context_switches'], hyb['context_switches']))
        
        # Energy Score (Formula: Active Time + 0.5 * Switches)
        energy_std = std['cpu_time'] + (std['context_switches'] * 0.5)
        energy_hyb = hyb['cpu_time'] + (hyb['context_switches'] * 0.5)
        self.set_row("Energy Impact", f"{energy_std:.1f}", f"{energy_hyb:.1f}", diff(energy_std, energy_hyb))

    def set_row(self, key, v1, v2, v3):
        lbls = self.metrics_labels[key]
        lbls[0].configure(text=v1)
        lbls[1].configure(text=v2)
        lbls[2].configure(text=v3)
