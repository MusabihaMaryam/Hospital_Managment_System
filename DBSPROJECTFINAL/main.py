import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from ttkbootstrap import Style
from patient_module import PatientModule
from laboratory_module import LaboratoryModule
from staff_module import StaffModule
from database import db

class HospitalManagementSystem(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # Configure main window
        self.title("Hospital Management System")
        self.geometry("1200x800")
        self.style = Style(theme='minty')
        
        # Initialize database connection
        if not db.connect():
            messagebox.showerror("Error", "Failed to connect to database")
            self.destroy()
            return
        
        # Create container frame
        container = ttk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        
        # Initialize frames
        self.frames = {}
        
        for F in (PatientModule, LaboratoryModule, StaffModule):
            frame = F(container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
        # Show the default frame
        self.show_frame("PatientModule")
        
        # Create navigation menu
        self.create_navigation()
        
        # Bind window close event
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_navigation(self):
        """Create the navigation menu"""
        nav_frame = ttk.Frame(self)
        nav_frame.pack(side="left", fill="y", padx=5, pady=5)
        
        buttons = [
            ("Patient Management", "PatientModule"),
            ("Laboratory", "LaboratoryModule"),
            ("Staff Management", "StaffModule")
        ]
        
        for text, frame_name in buttons:
            btn = ttk.Button(
                nav_frame,
                text=text,
                command=lambda f=frame_name: self.show_frame(f),
                width=20
            )
            btn.pack(pady=5)

    def show_frame(self, frame_name):
        """Show a frame for the given frame name"""
        frame = self.frames[frame_name]
        frame.tkraise()

    def on_close(self):
        """Handle window close event"""
        db.disconnect()
        self.destroy()

if __name__ == "__main__":
    app = HospitalManagementSystem()
    app.mainloop()