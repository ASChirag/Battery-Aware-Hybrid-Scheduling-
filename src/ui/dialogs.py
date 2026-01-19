import customtkinter as ctk
from .styles import Theme

class AddProcessDialog(ctk.CTkToplevel):
    def __init__(self, master, on_submit):
        super().__init__(master)
        self.on_submit = on_submit
        self.title("Add Process")
        self.geometry("300x250")
        self.resizable(False, False)
        
        # Bring to front
        self.attributes("-topmost", True)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self, text="Manual Process Entry", font=Theme.FONT_SUBHEADER).grid(row=0, column=0, columnspan=2, pady=15)
        
        ctk.CTkLabel(self, text="Burst Time:", font=Theme.FONT_BODY).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.entry_burst = ctk.CTkEntry(self, placeholder_text="e.g. 5")
        self.entry_burst.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        
        ctk.CTkLabel(self, text="Priority:", font=Theme.FONT_BODY).grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.entry_prio = ctk.CTkEntry(self, placeholder_text="e.g. 1")
        self.entry_prio.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        
        self.btn_submit = ctk.CTkButton(self, text="Add Process", command=self.submit, fg_color=Theme.COLOR_SUCCESS)
        self.btn_submit.grid(row=3, column=0, columnspan=2, pady=20)
        
    def submit(self):
        try:
            burst = int(self.entry_burst.get())
            prio = int(self.entry_prio.get())
            if burst > 0:
                self.on_submit(burst, prio)
                self.destroy()
        except ValueError:
            pass # Ignore invalid input
