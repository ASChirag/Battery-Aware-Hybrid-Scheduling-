import customtkinter as ctk

class Theme:
    # Color Palette
    COLOR_BG = "#1a1a1a"        # Dark Background
    COLOR_CARD = "#2b2b2b"      # Card Background
    COLOR_ACCENT = "#1f538d"    # Primary Blue
    COLOR_ACCENT_HOVER = "#14375e"
    
    COLOR_SUCCESS = "#2cc985"   # Green
    COLOR_WARNING = "#e2b22d"   # Yellow/Orange
    COLOR_DANGER = "#e25555"    # Red
    
    FONT_HEADER = ("Segoe UI", 24, "bold")
    FONT_SUBHEADER = ("Segoe UI", 16, "bold")
    FONT_BODY = ("Segoe UI", 12)
    FONT_MONO = ("Consolas", 12)

class Card(ctk.CTkFrame):
    def __init__(self, master, title=None, **kwargs):
        super().__init__(master, fg_color=Theme.COLOR_CARD, corner_radius=10, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.rows = 0
        
        if title:
            # Title Bar
            self.title_lbl = ctk.CTkLabel(self, text=title, font=Theme.FONT_SUBHEADER, text_color="white", anchor="w")
            self.title_lbl.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
            self.rows += 1
            
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=self.rows, column=0, sticky="nsew", padx=10, pady=10)
        self.content_frame.grid_columnconfigure(0, weight=1)

    def add_widget(self, widget):
        widget.pack(in_=self.content_frame, fill="x", pady=5)
