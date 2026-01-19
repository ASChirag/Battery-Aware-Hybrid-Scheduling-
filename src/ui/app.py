import customtkinter as ctk
import os
from PIL import Image

from backend.dual_scheduler_manager import DualSchedulerManager
from ui.views.dashboard import DashboardView
from ui.views.visualization import VisualizationView
from ui.views.control_panel import ControlPanel
from ui.views.comparison import ComparisonView
# from ui.views.about import AboutView

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Battery-Aware Hybrid Scheduling Simulator")
        self.geometry("1100x700")

        # Set theme
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Backend - DUAL
        self.dual_manager = DualSchedulerManager()
        # For legacy views, we default to the "Hybrid" (Smart) scheduler
        self.scheduler = self.dual_manager.hybrid 

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Navigation Sidebar
        self.setup_sidebar()

        # Main Content Area
        self.frames = {}
        self.setup_frames()

        # Start Loop
        self.select_frame("Dashboard")
        self.update_simulation()
        
    def setup_sidebar(self):
        # Sidebar with slightly darker/lighter shade
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#111111")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="⚡ Scheduler\n    Sim 2026", font=("Segoe UI", 22, "bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 20))

        # Helper method for buttons
        def create_nav_btn(text, cmd, row):
            btn = ctk.CTkButton(self.sidebar_frame, text=text, command=cmd, 
                                font=("Segoe UI", 14), height=40, anchor="w", 
                                fg_color="transparent", hover_color="#333333", border_spacing=15)
            btn.grid(row=row, column=0, sticky="ew", padx=10, pady=5)
            return btn

        self.btn_dashboard = create_nav_btn("📊  Dashboard", lambda: self.select_frame("Dashboard"), 1)
        self.btn_viz = create_nav_btn("👁  Visualization", lambda: self.select_frame("Visualization"), 2)
        self.btn_comp = create_nav_btn("⚖  Comparison", lambda: self.select_frame("Comparison"), 3)
        self.btn_control = create_nav_btn("⚙  Control Panel", lambda: self.select_frame("Control Panel"), 4)
        # self.btn_about = create_nav_btn("ℹ  About", lambda: self.select_frame("About"), 4)

    def setup_frames(self):
        # Create all views
        self.frames["Dashboard"] = DashboardView(self, self.scheduler)
        self.frames["Visualization"] = VisualizationView(self, self.scheduler)
        self.frames["Comparison"] = ComparisonView(self, self.dual_manager)
        # Note: Control Panel needs to talk to Dual Manager to control both
        # But our Control Panel is wired to 'scheduler'. 
        # We need to bridge it or update ControlPanel to handle Dual interaction for global pause/manual.
        # Quick fix: Pass dual_manager to ControlPanel if it supports it, OR
        # Have control panel only control Hybrid? No, pause should pause both.
        # Let's wrap simple controls.
        self.frames["Control Panel"] = ControlPanel(self, self.dual_manager) 
        
        for frame in self.frames.values():
            frame.grid(row=0, column=1, sticky="nsew")
            
    def select_frame(self, name):
        # Show selected frame
        frame = self.frames[name]
        frame.tkraise()
        
        # Highlight active
        btns = {
            "Dashboard": self.btn_dashboard,
            "Visualization": self.btn_viz,
            "Comparison": self.btn_comp,
            "Control Panel": self.btn_control,
            # "About": self.btn_about
        }
        
        for key, btn in btns.items():
            if key == name:
                btn.configure(fg_color="#1f538d") # Active Color
            else:
                btn.configure(fg_color="transparent")

        
    def update_simulation(self):
        # 1. Tick the DUAL backend
        self.dual_manager.tick()
        
        # 2. Get DUAL state
        dual_state = self.dual_manager.get_state()
        
        # 3. Update all views
        # Dash/Viz only see Hybrid state
        self.frames["Dashboard"].update_view(dual_state["hybrid"])
        self.frames["Visualization"].update_view(dual_state["hybrid"])
        
        # Comparison sees both
        self.frames["Comparison"].update_view(dual_state)
        
        # Control Panel likely doesn't update view content, just stats?
        # It's fine.
            
        # 4. Schedule next update
        self.after(200, self.update_simulation)
