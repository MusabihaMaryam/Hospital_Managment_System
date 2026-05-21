import tkinter as tk
from tkinter import ttk, messagebox
from ttkbootstrap import Style
from database import db
from ui_components import *

class LaboratoryModule(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.style = Style()
        
        self.create_widgets()
        self.load_test_reports()

    def create_widgets(self):
        """Create all widgets for the laboratory module"""
        # Header
        self.header = HeaderFrame(self, title="LABORATORY MANAGEMENT")
        self.header.pack(fill=tk.X, pady=5)
        
        # Main content area
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Test form
        form_frame = ttk.LabelFrame(content_frame, text="Test Report", padding=10)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Test form fields
        self.test_id = ModernEntry(form_frame, "Test ID")
        self.test_id.pack(fill=tk.X, pady=5)
        
        self.patient_id = ModernEntry(form_frame, "Patient ID")
        self.patient_id.pack(fill=tk.X, pady=5)
        
        # Button to search for patient
        patient_search_btn = ttk.Button(
            form_frame, 
            text="Find Patient", 
            command=self.find_patient,
            style='info.TButton'
        )
        patient_search_btn.pack(fill=tk.X, pady=5)
        
        self.patient_name = ModernEntry(form_frame, "Patient Name", state='readonly')
        self.patient_name.pack(fill=tk.X, pady=5)
        
        self.test_type = ModernCombobox(
            form_frame, 
            "Test Type", 
            values=["Blood Test", "Urine Test", "X-Ray", "MRI", "CT Scan", "Ultrasound"]
        )
        self.test_type.pack(fill=tk.X, pady=5)
        
        self.test_date = ModernEntry(form_frame, "Test Date")
        self.test_date.pack(fill=tk.X, pady=5)
        
        self.test_result = ModernText(form_frame, "Test Result", height=5)
        self.test_result.pack(fill=tk.X, pady=5)
        
        # Action buttons
        self.action_buttons = ActionButtons(
            form_frame,
            save_cmd=self.save_test_report,
            delete_cmd=self.delete_test_report,
            reset_cmd=self.reset_form,
            exit_cmd=self.controller.destroy
        )
        self.action_buttons.pack(fill=tk.X, pady=10)
        
        # Right panel - Test reports list
        list_frame = ttk.LabelFrame(content_frame, text="Test Reports", padding=10)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Search bar
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        search_btn = ttk.Button(
            search_frame, 
            text="Search", 
            command=self.search_test_reports,
            style='info.TButton'
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Test reports treeview
        self.test_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "PatientID", "PatientName", "TestType", "TestDate"),
            show="headings",
            selectmode="browse"
        )
        
        # Configure columns
        self.test_tree.heading("ID", text="Test ID")
        self.test_tree.heading("PatientID", text="Patient ID")
        self.test_tree.heading("PatientName", text="Patient Name")
        self.test_tree.heading("TestType", text="Test Type")
        self.test_tree.heading("TestDate", text="Test Date")
        
        self.test_tree.column("ID", width=80)
        self.test_tree.column("PatientID", width=80)
        self.test_tree.column("PatientName", width=150)
        self.test_tree.column("TestType", width=120)
        self.test_tree.column("TestDate", width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.test_tree.yview)
        self.test_tree.configure(yscrollcommand=scrollbar.set)
        self.test_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.test_tree.bind("<<TreeviewSelect>>", self.on_test_select)
        
        # Status bar
        self.status_bar = StatusBar(self)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def load_test_reports(self):
        """Load test reports from database into treeview"""
        query = """
        SELECT t.T_ID, t.P_ID, p.P_name, t.test_type, t.test_date
        FROM TEST_REPORT t
        JOIN PATIENT p ON t.P_ID = p.P_ID
        ORDER BY t.T_ID DESC
        """
        tests = db.execute_query(query)
        
        if tests is not None:
            self.test_tree.delete(*self.test_tree.get_children())
            for test in tests:
                self.test_tree.insert("", tk.END, values=(
                    test["T_ID"],
                    test["P_ID"],
                    test["P_NAME"],
                    test["TEST_TYPE"],
                    test["TEST_DATE"]
                ))
            self.status_bar.set_status(f"Loaded {len(tests)} test reports")

    def search_test_reports(self):
        """Search test reports by patient name or test ID"""
        search_term = self.search_entry.get()
        if not search_term:
            self.load_test_reports()
            return
        
        query = """
        SELECT t.T_ID, t.P_ID, p.P_name, t.test_type, t.test_date
        FROM TEST_REPORT t
        JOIN PATIENT p ON t.P_ID = p.P_ID
        WHERE p.P_name LIKE :search OR t.T_ID = :id
        ORDER BY t.T_ID DESC
        """
        
        try:
            # Try to convert search term to integer for ID search
            test_id = int(search_term)
            params = {"search": f"%{search_term}%", "id": test_id}
        except ValueError:
            params = {"search": f"%{search_term}%", "id": -1}
        
        tests = db.execute_query(query, params)
        
        if tests is not None:
            self.test_tree.delete(*self.test_tree.get_children())
            for test in tests:
                self.test_tree.insert("", tk.END, values=(
                    test["T_ID"],
                    test["P_ID"],
                    test["P_NAME"],
                    test["TEST_TYPE"],
                    test["TEST_DATE"]
                ))
            self.status_bar.set_status(f"Found {len(tests)} matching test reports")

    def on_test_select(self, event):
        """When a test report is selected from the treeview, load its details"""
        selected_item = self.test_tree.selection()
        if not selected_item:
            return
            
        test_id = self.test_tree.item(selected_item)["values"][0]
        self.load_test_details(test_id)

    def load_test_details(self, test_id: int):
        """Load detailed information for a specific test report"""
        query = """
        SELECT t.T_ID, t.P_ID, p.P_name, t.test_type, t.test_date, t.result
        FROM TEST_REPORT t
        JOIN PATIENT p ON t.P_ID = p.P_ID
        WHERE t.T_ID = :id
        """
        test = db.execute_query(query, {"id": test_id})
        
        if test and len(test) == 1:
            test = test[0]
            self.test_id.set(test["T_ID"])
            self.patient_id.set(test["P_ID"])
            self.patient_name.set(test["P_NAME"])
            self.test_type.set(test["TEST_TYPE"])
            self.test_date.set(test["TEST_DATE"])
            self.test_result.set(test["RESULT"])
            
            self.status_bar.set_status(f"Loaded test report ID: {test_id}")

    def find_patient(self):
        """Find patient by ID and populate patient name"""
        patient_id = self.patient_id.get()
        if not patient_id:
            messagebox.showwarning("Warning", "Please enter a patient ID")
            return
            
        query = "SELECT P_ID, P_name FROM PATIENT WHERE P_ID = :id"
        patient = db.execute_query(query, {"id": patient_id})
        
        if patient and len(patient) == 1:
            patient = patient[0]
            self.patient_name.set(patient["P_NAME"])
            self.status_bar.set_status(f"Found patient: {patient['P_NAME']}")
        else:
            messagebox.showerror("Error", f"Patient with ID {patient_id} not found")
            self.patient_name.set("")

    def save_test_report(self):
        """Save or update test report information"""
        test_id = self.test_id.get()
        patient_id = self.patient_id.get()
        test_type = self.test_type.get()
        test_date = self.test_date.get()
        test_result = self.test_result.get()
        
        # Validate required fields
        if not patient_id or not test_type or not test_date:
            messagebox.showerror("Error", "Patient ID, Test Type, and Test Date are required fields")
            return
            
        # Verify patient exists
        query = "SELECT 1 FROM PATIENT WHERE P_ID = :id"
        patient_exists = db.execute_query(query, {"id": patient_id})
        if not patient_exists:
            messagebox.showerror("Error", f"Patient with ID {patient_id} does not exist")
            return
        
        if test_id:  # Update existing test report
            query = """
            UPDATE TEST_REPORT
            SET P_ID = :patient_id,
                test_type = :test_type,
                test_date = :test_date,
                result = :result
            WHERE T_ID = :id
            """
            params = {
                "id": test_id,
                "patient_id": patient_id,
                "test_type": test_type,
                "test_date": test_date,
                "result": test_result
            }
            
            result = db.execute_query(query, params, commit=True)
            if result is not None:
                messagebox.showinfo("Success", "Test report updated successfully")
                self.load_test_reports()
        else:  # Insert new test report
            # Get next test ID
            query = "SELECT COALESCE(MAX(T_ID), 0) + 1 FROM TEST_REPORT"
            next_id = db.execute_query(query)[0]["COALESCE(MAX(T_ID),0)+1"]
            
            query = """
            INSERT INTO TEST_REPORT (T_ID, P_ID, test_type, test_date, result)
            VALUES (:id, :patient_id, :test_type, :test_date, :result)
            """
            params = {
                "id": next_id,
                "patient_id": patient_id,
                "test_type": test_type,
                "test_date": test_date,
                "result": test_result
            }
            
            result = db.execute_query(query, params, commit=True)
            if result is not None:
                messagebox.showinfo("Success", f"New test report added with ID: {next_id}")
                self.reset_form()
                self.load_test_reports()

    def delete_test_report(self):
        """Delete the selected test report"""
        test_id = self.test_id.get()
        if not test_id:
            messagebox.showwarning("Warning", "No test report selected to delete")
            return
            
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete test report ID: {test_id}?\nThis action cannot be undone."
        )
        
        if confirm:
            query = "DELETE FROM TEST_REPORT WHERE T_ID = :id"
            result = db.execute_query(query, {"id": test_id}, commit=True)
            
            if result is not None:
                messagebox.showinfo("Success", "Test report deleted successfully")
                self.reset_form()
                self.load_test_reports()

    def reset_form(self):
        """Reset all form fields"""
        self.test_id.clear()
        self.patient_id.clear()
        self.patient_name.clear()
        self.test_type.clear()
        self.test_date.clear()
        self.test_result.clear()
        self.status_bar.set_status("Ready")