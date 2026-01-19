import customtkinter as ctk
from ..styles import Theme, Card
from ..dialogs import AddProcessDialog

class ControlPanel(ctk.CTkFrame):
    def __init__(self, master, manager):
        super().__init__(master, fg_color="transparent")
        self.manager = manager
        # Compatibility: DualManager has 'set_paused', Single Scheduler has 'paused' attribute.
        # App wraps DualManager.
        
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header = ctk.CTkLabel(self, text="Control Panel", font=Theme.FONT_HEADER, anchor="w")
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        # Simulation Controls Card
        self.sim_card = Card(self, title="Simulation Controls")
        self.sim_card.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        self.pause_btn = ctk.CTkButton(self.sim_card.content_frame, text="Pause Simulation", command=self.toggle_pause,
                                       height=40, font=("Segoe UI", 14), fg_color=Theme.COLOR_ACCENT)
        self.pause_btn.pack(pady=10, fill="x", padx=20)
        
        # Override Controls Card
        self.override_card = Card(self, title="Battery Override (Demo Status)")
        self.override_card.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        
        self.manual_var = ctk.BooleanVar(value=False)
        self.manual_switch = ctk.CTkSwitch(self.override_card.content_frame, text="Enable Manual Override", 
                                           variable=self.manual_var, command=self.toggle_manual, font=("Segoe UI", 14))
        self.manual_switch.pack(pady=15, padx=20, anchor="w")
        
        self.slider_lbl = ctk.CTkLabel(self.override_card.content_frame, text="Simulated Battery: 100%", font=("Segoe UI", 14))
        self.slider_lbl.pack(pady=(5, 5))
        
        self.battery_slider = ctk.CTkSlider(self.override_card.content_frame, from_=0, to=100, command=self.update_manual_battery)
        self.battery_slider.pack(pady=(0, 20), padx=20, fill="x")
        self.battery_slider.set(100)
        
        self.slider_enabled(False)
        
        # Process Controls Card
        self.proc_card = Card(self, title="Process Controls")
        self.proc_card.grid(row=3, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_add_proc = ctk.CTkButton(self.proc_card.content_frame, text="Add Process", command=self.open_add_process,
                                          height=40, font=("Segoe UI", 14), fg_color=Theme.COLOR_ACCENT)
        self.btn_add_proc.pack(pady=10, fill="x", padx=20)
        
        # Instructions
        self.info_card = Card(self, title="Instructions")
        self.info_card.grid(row=4, column=0, padx=10, pady=10, sticky="ew")
        
        instr = """
        - Use 'Manual Override' to test different battery levels.
        - The Scheduler will switch algorithms automatically:
           > 60% : Mode 1 (HRRN)
           20-60%: Mode 2 (Adaptive RR)
           < 20% : Mode 3 (SJF)
        """
        ctk.CTkLabel(self.info_card.content_frame, text=instr, justify="left", font=("Segoe UI", 12)).pack(padx=10, pady=5)
        
        self.is_paused = False

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        # Call Dual Manager method
        if hasattr(self.manager, 'set_paused'):
            self.manager.set_paused(self.is_paused)
        else:
            self.manager.paused = self.is_paused
            
        if self.is_paused:
            self.pause_btn.configure(text="Resume Simulation", fg_color=Theme.COLOR_WARNING)
        else:
            self.pause_btn.configure(text="Pause Simulation", fg_color=Theme.COLOR_ACCENT)
            
    def toggle_manual(self):
        is_manual = self.manual_var.get()
        if hasattr(self.manager, 'set_manual_override'):
            self.manager.set_manual_override(is_manual, int(self.battery_slider.get()))
        else:
            self.manager.manual_mode = is_manual
            if is_manual: self.manager.manual_battery_level = int(self.battery_slider.get())
            
        self.slider_enabled(is_manual)

    def update_manual_battery(self, value):
        val = int(value)
        self.slider_lbl.configure(text=f"Simulated Battery: {val}%")
        if self.manual_var.get():
            if hasattr(self.manager, 'set_manual_override'):
                 self.manager.set_manual_override(True, val)
            else:
                 self.manager.manual_battery_level = val

    def slider_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        self.battery_slider.configure(state=state)
        
    def open_add_process(self):
        AddProcessDialog(self, self.on_process_added)
        
    def on_process_added(self, burst, prio):
        # We need to access the manager. But wait, self.manager might be DualManager (app.py) or SchedulerManager.
        # If it's DualManager, we might needed to forward it.
        # Assuming single scheduler for now based on file content, but let's check safety.
        # Actually in App (main.py imports App from ui.app), we should see what it passes.
        # Let's assume manager has inject_manual_process or we can add it to DualManager if needed.
        # For safety if DualManager wraps it:
        if hasattr(self.manager, 'scheduler1'):
             # It is DualManager
             self.manager.scheduler1.inject_manual_process(burst, prio)
             # Maybe scheduler2 too? Usually manual process implies specialized test. Let's just add to scheduler1 (Monitor 1) or both?
             # Let's just try to call inject_manual_process on manager first.
        if hasattr(self.manager, 'inject_manual_process'):
             self.manager.inject_manual_process(burst, prio)
        
    def update_view(self, state):
        pass
