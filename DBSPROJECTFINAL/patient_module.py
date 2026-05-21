from cmath import e
import tkinter as tk
from tkinter import ttk, messagebox
import oracledb
from ttkbootstrap import Style
from database import db
from ui_components import *
from datetime import datetime

class PatientModule(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.style = Style()
        
        self.create_widgets()
        self.load_patient_data()

    def create_widgets(self):
        """Create all widgets for the patient module"""
        # Header
        self.header = HeaderFrame(self, title="PATIENT MANAGEMENT")
        self.header.pack(fill=tk.X, pady=5)
        
        # Main content area
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Patient form
        form_frame = ttk.LabelFrame(content_frame, text="Patient Information", padding=10)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Patient form fields
        self.patient_id = ModernEntry(form_frame, "Patient ID")
        self.patient_id.pack(fill=tk.X, pady=5)
        
        self.patient_name = ModernEntry(form_frame, "Patient Name")
        self.patient_name.pack(fill=tk.X, pady=5)
        
        self.gender = ModernCombobox(form_frame, "Gender", values=["Male", "Female", "Other"])
        self.gender.pack(fill=tk.X, pady=5)
        
        self.dob = ModernEntry(form_frame, "Date of Birth (DD-MM-YYYY)")
        self.dob.pack(fill=tk.X, pady=5)
        
        self.address = ModernText(form_frame, "Patient Address", height=3)
        self.address.pack(fill=tk.X, pady=5)
        
        self.blood_group = ModernCombobox(
            form_frame, 
            "Blood Group", 
            values=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", ""]
        )
        self.blood_group.pack(fill=tk.X, pady=5)
        
        self.phone = ModernEntry(form_frame, "Phone Number")
        self.phone.pack(fill=tk.X, pady=5)
        
        # Action buttons
        self.action_buttons = ActionButtons(
            form_frame,
            save_cmd=self.save_patient,
            delete_cmd=self.delete_patient,
            reset_cmd=self.reset_form,
            exit_cmd=self.controller.destroy
        )
        self.action_buttons.pack(fill=tk.X, pady=10)
        
        # Right panel - Patient list
        list_frame = ttk.LabelFrame(content_frame, text="Patient Records", padding=10)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Search bar
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        search_btn = ttk.Button(
            search_frame, 
            text="Search", 
            command=self.search_patients,
            style='info.TButton'
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Patient list treeview
        self.patient_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "Name", "Gender", "Age", "Phone"),
            show="headings",
            selectmode="browse"
        )
        
        # Configure columns
        self.patient_tree.heading("ID", text="ID")
        self.patient_tree.heading("Name", text="Name")
        self.patient_tree.heading("Gender", text="Gender")
        self.patient_tree.heading("Age", text="Age")
        self.patient_tree.heading("Phone", text="Phone")
        
        self.patient_tree.column("ID", width=50)
        self.patient_tree.column("Name", width=150)
        self.patient_tree.column("Gender", width=80)
        self.patient_tree.column("Age", width=50)
        self.patient_tree.column("Phone", width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.patient_tree.yview)
        self.patient_tree.configure(yscrollcommand=scrollbar.set)
        self.patient_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.patient_tree.bind("<<TreeviewSelect>>", self.on_patient_select)
        
        # Status bar
        self.status_bar = StatusBar(self)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def load_patient_data(self):
        """Load patient data from database into treeview"""
        try:
            query = """
            SELECT P_ID, P_name, P_gender, 
                   FLOOR(MONTHS_BETWEEN(SYSDATE, P_DOB)/12) as age,
                   U_phoneno
            FROM PATIENT
            ORDER BY P_ID
            """
            patients = db.execute_query(query)
            
            if patients is None:
                messagebox.showerror("Error", "Failed to load patient data from database")
                return
                
            self.patient_tree.delete(*self.patient_tree.get_children())
            for patient in patients:
                self.patient_tree.insert("", tk.END, values=(
                    patient["P_ID"],
                    patient["P_NAME"],
                    patient["P_GENDER"],
                    patient["AGE"],
                    patient["U_PHONENO"]
                ))
            self.status_bar.set_status(f"Loaded {len(patients)} patients")
            
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load patients: {str(e)}")

    def search_patients(self):
        """Search patients by name or ID"""
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_patient_data()
            return
        
        try:
            query = """
            SELECT P_ID, P_name, P_gender, 
                   FLOOR(MONTHS_BETWEEN(SYSDATE, P_DOB)/12) as age,
                   U_phoneno
            FROM PATIENT
            WHERE UPPER(P_name) LIKE UPPER(:search) OR P_ID = :id
            ORDER BY P_ID
            """
            
            # Try to convert search term to integer for ID search
            try:
                patient_id = int(search_term)
                params = {"search": f"%{search_term}%", "id": patient_id}
            except ValueError:
                params = {"search": f"%{search_term}%", "id": -1}
            
            patients = db.execute_query(query, params)
            
            if patients is None:
                messagebox.showerror("Error", "Database query failed")
                return
                
            self.patient_tree.delete(*self.patient_tree.get_children())
            for patient in patients:
                self.patient_tree.insert("", tk.END, values=(
                    patient["P_ID"],
                    patient["P_NAME"],
                    patient["P_GENDER"],
                    patient["AGE"],
                    patient["U_PHONENO"]
                ))
            self.status_bar.set_status(f"Found {len(patients)} matching patients")
            
        except Exception as e:
            messagebox.showerror("Search Error", f"Failed to search patients: {str(e)}")

    def on_patient_select(self, event):
        """When a patient is selected from the treeview, load their details"""
        selected_item = self.patient_tree.selection()
        if not selected_item:
            return
            
        patient_id = self.patient_tree.item(selected_item)["values"][0]
        self.load_patient_details(patient_id)

    def load_patient_details(self, patient_id: int):
        """Load detailed information for a specific patient"""
        try:
            query = """
            SELECT P_ID, P_name, P_gender, 
                   TO_CHAR(P_DOB, 'DD-MM-YYYY') as dob_str,
                   P_address, P_bloodgroup, U_phoneno
            FROM PATIENT
            WHERE P_ID = :id
            """
            patient = db.execute_query(query, {"id": patient_id})
            
            if not patient or len(patient) != 1:
                messagebox.showerror("Error", f"Patient with ID {patient_id} not found")
                return
                
            patient = patient[0]
            self.patient_id.set(patient["P_ID"])
            self.patient_name.set(patient["P_NAME"])
            self.gender.set(patient["P_GENDER"])
            self.dob.set(patient["DOB_STR"])
            self.address.set(patient["P_ADDRESS"] or "")
            self.blood_group.set(patient["P_BLOODGROUP"] or "")
            self.phone.set(patient["U_PHONENO"] or "")
            
            self.status_bar.set_status(f"Loaded details for patient ID: {patient_id}")
            
        except Exception as e:
            messagebox.showerror("Load Error", f"Failed to load patient details: {str(e)}")

    def save_patient(self):
        """Save or update patient information"""
        try:
            patient_id = self.patient_id.get()
            name = self.patient_name.get().strip()
            gender = self.gender.get().strip()
            dob_str = self.dob.get().strip()
            address = self.address.get().strip()
            blood_group = self.blood_group.get().strip()
            phone = self.phone.get().strip()
            
            # Validate required fields
            if not all([name, gender, dob_str]):
                messagebox.showerror("Error", "Name, Gender and Date of Birth are required")
                return

            
            # Validate date format
            try:
                dob_date = datetime.strptime(dob_str, '%d-%m-%Y')
                if dob_date > datetime.now():
                    messagebox.showerror("Error", "Date of birth cannot be in the future")
                    return
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid date: {str(e)}\nPlease use DD-MM-YYYY format")
                return
            

            params = {
                    "id": patient_id,
                    "name": name,
                    "gender": gender,
                    "dob": dob_str,
                    "address": address if address else None,
                    "blood_group": blood_group if blood_group else None,
                    "phone": phone if phone else None
                }
            
            print("Debug - Update Parameters:", params)  # Debug output

            if patient_id:  # Update existing patient
            # add this below line
                print(f"Attempting to update patient with: {params}")
                
                query = """
                UPDATE PATIENT
                SET P_name = :name,
                    P_gender = :gender,
                    P_DOB = TO_DATE(:dob, 'DD-MM-YYYY'),
                    P_address = :address,
                    P_bloodgroup = :blood_group,
                    U_phoneno = :phone
                WHERE P_ID = :id
                """
               
                
                result = db.execute_query(query, params, commit=True)
                
                if result is None:
                    messagebox.showerror("Error", "Update failed - no rows affected")
                    return
                
                    
                messagebox.showinfo("Success", "Patient information updated successfully")
                self.load_patient_data()
                
            else:  # Insert new patient
                # Get next patient ID from sequence
                query = "SELECT patient_id_seq.NEXTVAL FROM DUAL"
                next_id = db.execute_query(query)[0]["NEXTVAL"]
                params["id"] = next_id
                
                query = """
                INSERT INTO PATIENT (
                    P_ID, P_name, P_gender, P_DOB, 
                    P_address, P_bloodgroup, U_phoneno
                )
                VALUES (
                    :id, :name, :gender, TO_DATE(:dob, 'DD-MM-YYYY'),
                    :address, :blood_group, :phone
                )
                """
               
                
                result = db.execute_query(query, params, commit=True)
                
                if result is None:
                    messagebox.showerror("Error", "Failed to Insert patient")
                    return
                
                messagebox.showinfo("Success", f"New patient added with ID: {next_id}")
                self.reset_form()
                self.load_patient_data()

        except oracledb.Error as e:
         error_obj, = e.args
         messagebox.showerror("Database Error", 
            f"Oracle Error {error_obj.code}:\n"
            f"{error_obj.message}\n"
            f"Context: {error_obj.context}")
         db.connection.rollback()
        except Exception as e:
         messagebox.showerror("System Error", f"Unexpected error: {str(e)}")
        db.connection.rollback()


    

    def delete_patient(self):
        """Delete the selected patient"""
        patient_id = self.patient_id.get()
        if not patient_id:
            messagebox.showwarning("Warning", "No patient selected to delete")
            return
            
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete patient ID: {patient_id}?\nThis action cannot be undone."
        )
        
        if not confirm:
            return
            
        try:
            query = "DELETE FROM PATIENT WHERE P_ID = :id"
            result = db.execute_query(query, {"id": patient_id}, commit=True)
            
            if result is None:
                messagebox.showerror("Error", "Failed to delete patient from database")
                return
                
            messagebox.showinfo("Success", "Patient deleted successfully")
            self.reset_form()
            self.load_patient_data()
            
        except Exception as e:
            messagebox.showerror("Delete Error", f"Failed to delete patient: {str(e)}")
            db.connection.rollback()

    def reset_form(self):
        """Reset all form fields"""
        self.patient_id.clear()
        self.patient_name.clear()
        self.gender.clear()
        self.dob.clear()
        self.address.clear()
        self.blood_group.clear()
        self.phone.clear()
        self.status_bar.set_status("Ready")