import tkinter as tk
from tkinter import ttk
from ttkbootstrap import Style
from PIL import Image, ImageTk

class HeaderFrame(ttk.Frame):
    """Header frame with hospital logo and title"""
    def __init__(self, master, title="HOSPITAL MANAGEMENT SYSTEM"):
        super().__init__(master)
        self.style = Style()
        
        # Hospital logo and title
        self.logo_label = ttk.Label(self, text="ANSO HOSPITAL", font=('Helvetica', 16, 'bold'))
        self.logo_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        self.title_label = ttk.Label(self, text=title, font=('Helvetica', 14))
        self.title_label.pack(side=tk.LEFT, expand=True, padx=10)
        
        # Contact information
        self.contact_label = ttk.Label(self, text="HELPLINE: +91-11-345875", font=('Helvetica', 10))
        self.contact_label.pack(side=tk.RIGHT, padx=10)

class NavigationPanel(ttk.Frame):
    """Navigation panel with buttons for different modules"""
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        
        # Configure style
        self.style = Style()
        self.configure(style='primary.TFrame')
        
        # Navigation buttons
        buttons = [
            ("Patient Management", self.show_patient_module),
            ("Laboratory", self.show_lab_module),
            ("Staff Management", self.show_staff_module),
            ("Appointments", self.show_appointment_module),
            ("Billing", self.show_billing_module)
        ]
        
        for text, command in buttons:
            btn = ttk.Button(
                self, 
                text=text, 
                command=command,
                width=20,
                style='primary.TButton'
            )
            btn.pack(pady=5, padx=5, fill=tk.X)

    def show_patient_module(self):
        self.controller.show_frame("PatientModule")

    def show_lab_module(self):
        self.controller.show_frame("LaboratoryModule")

    def show_staff_module(self):
        self.controller.show_frame("StaffModule")

    def show_appointment_module(self):
        self.controller.show_frame("AppointmentModule")

    def show_billing_module(self):
        self.controller.show_frame("BillingModule")

class StatusBar(ttk.Frame):
    """Status bar at the bottom of the window"""
    def __init__(self, master):
        super().__init__(master)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        self.status_label = ttk.Label(self, textvariable=self.status_var)
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Add any additional status indicators here
        self.time_label = ttk.Label(self, text="")
        self.time_label.pack(side=tk.RIGHT, padx=10)
        self.update_time()

    def update_time(self):
        """Update the time display"""
        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.after(1000, self.update_time)

    def set_status(self, message: str):
        """Set the status message"""
        self.status_var.set(message)

class ModernEntry(ttk.Frame):
    """Modern styled entry with label"""
    def __init__(self, master, label_text, **kwargs):
        super().__init__(master)
        
        self.label = ttk.Label(self, text=label_text, width=15)
        self.label.pack(side=tk.LEFT, padx=5)
        
        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.entry_var, **kwargs)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

    def get(self) -> str:
        """Get the entry value"""
        return self.entry_var.get()

    def set(self, value: str):
        """Set the entry value"""
        self.entry_var.set(value)

    def clear(self):
        """Clear the entry"""
        self.entry_var.set("")

class ModernCombobox(ttk.Frame):
    """Modern styled combobox with label"""
    def __init__(self, master, label_text, values=None, **kwargs):
        super().__init__(master)
        
        self.label = ttk.Label(self, text=label_text, width=15)
        self.label.pack(side=tk.LEFT, padx=5)
        
        self.combo_var = tk.StringVar()
        self.combobox = ttk.Combobox(
            self, 
            textvariable=self.combo_var,
            values=values or [],
            **kwargs
        )
        self.combobox.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

    def get(self) -> str:
        """Get the combobox value"""
        return self.combo_var.get()

    def set(self, value: str):
        """Set the combobox value"""
        self.combo_var.set(value)

    def clear(self):
        """Clear the combobox"""
        self.combo_var.set("")

class ModernText(ttk.Frame):
    """Modern styled text widget with label"""
    def __init__(self, master, label_text, **kwargs):
        super().__init__(master)
        
        self.label = ttk.Label(self, text=label_text, width=15)
        self.label.pack(side=tk.TOP, anchor=tk.W, padx=5)
        
        self.text = tk.Text(self, **kwargs)
        self.scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=self.scrollbar.set)
        
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def get(self) -> str:
        """Get the text content"""
        return self.text.get("1.0", tk.END).strip()

    def set(self, content: str):
        """Set the text content"""
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)

    def clear(self):
        """Clear the text widget"""
        self.text.delete("1.0", tk.END)

class ActionButtons(ttk.Frame):
    """Standard action buttons (Save, Delete, Reset, Exit)"""
    def __init__(self, master, save_cmd=None, delete_cmd=None, reset_cmd=None, exit_cmd=None):
        super().__init__(master)
        
        self.save_btn = ttk.Button(
            self, 
            text="Save Data", 
            command=save_cmd,
            style='success.TButton'
        )
        self.save_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.delete_btn = ttk.Button(
            self, 
            text="Delete", 
            command=delete_cmd,
            style='danger.TButton'
        )
        self.delete_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.reset_btn = ttk.Button(
            self, 
            text="Reset", 
            command=reset_cmd,
            style='warning.TButton'
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.exit_btn = ttk.Button(
            self, 
            text="Exit", 
            command=exit_cmd,
            style='primary.TButton'
        )
        self.exit_btn.pack(side=tk.LEFT, padx=5, pady=5)