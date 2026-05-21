import tkinter as tk
from tkinter import ttk, messagebox
from ttkbootstrap import Style
from database import db
from ui_components import *

class StaffModule(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.style = Style()
        
        self.create_widgets()
        self.load_staff_data()
        self.load_departments()

    def create_widgets(self):
        """Create all widgets for the staff module"""
        # Header
        self.header = HeaderFrame(self, title="STAFF MANAGEMENT")
        self.header.pack(fill=tk.X, pady=5)
        
        # Main content area
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Staff form
        form_frame = ttk.LabelFrame(content_frame, text="Staff Information", padding=10)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Staff form fields
        self.staff_id = ModernEntry(form_frame, "Staff ID")
        self.staff_id.pack(fill=tk.X, pady=5)
        
        self.staff_name = ModernEntry(form_frame, "Staff Name")
        self.staff_name.pack(fill=tk.X, pady=5)
        
        self.gender = ModernCombobox(form_frame, "Gender", values=["Male", "Female", "Other"])
        self.gender.pack(fill=tk.X, pady=5)
        
        self.address = ModernText(form_frame, "Address", height=2)
        self.address.pack(fill=tk.X, pady=5)
        
        self.phone = ModernEntry(form_frame, "Phone Number")
        self.phone.pack(fill=tk.X, pady=5)
        
        self.department = ModernCombobox(form_frame, "Department")
        self.department.pack(fill=tk.X, pady=5)
        
        self.salary = ModernEntry(form_frame, "Salary")
        self.salary.pack(fill=tk.X, pady=5)
        
        self.qualification = ModernEntry(form_frame, "Qualification")
        self.qualification.pack(fill=tk.X, pady=5)
        
        # Role selection
        self.role_var = tk.StringVar(value="Employee")
        role_frame = ttk.LabelFrame(form_frame, text="Role", padding=5)
        role_frame.pack(fill=tk.X, pady=5)
        
        ttk.Radiobutton(role_frame, text="Employee", variable=self.role_var, value="Employee").pack(side=tk.LEFT)
        ttk.Radiobutton(role_frame, text="Doctor", variable=self.role_var, value="Doctor").pack(side=tk.LEFT)
        ttk.Radiobutton(role_frame, text="Nurse", variable=self.role_var, value="Nurse").pack(side=tk.LEFT)
        
        # Action buttons
        self.action_buttons = ActionButtons(
            form_frame,
            save_cmd=self.save_staff,
            delete_cmd=self.delete_staff,
            reset_cmd=self.reset_form,
            exit_cmd=self.controller.destroy
        )
        self.action_buttons.pack(fill=tk.X, pady=10)
        
        # Right panel - Staff list
        list_frame = ttk.LabelFrame(content_frame, text="Staff Records", padding=10)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Search bar
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        search_btn = ttk.Button(
            search_frame, 
            text="Search", 
            command=self.search_staff,
            style='info.TButton'
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Staff list treeview
        self.staff_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "Name", "Role", "Department", "Phone", "Salary"),
            show="headings",
            selectmode="browse"
        )
        
        # Configure columns
        self.staff_tree.heading("ID", text="ID")
        self.staff_tree.heading("Name", text="Name")
        self.staff_tree.heading("Role", text="Role")
        self.staff_tree.heading("Department", text="Department")
        self.staff_tree.heading("Phone", text="Phone")
        self.staff_tree.heading("Salary", text="Salary")
        
        self.staff_tree.column("ID", width=50)
        self.staff_tree.column("Name", width=150)
        self.staff_tree.column("Role", width=80)
        self.staff_tree.column("Department", width=120)
        self.staff_tree.column("Phone", width=100)
        self.staff_tree.column("Salary", width=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.staff_tree.yview)
        self.staff_tree.configure(yscrollcommand=scrollbar.set)
        self.staff_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.staff_tree.bind("<<TreeviewSelect>>", self.on_staff_select)
        
        # Status bar
        self.status_bar = StatusBar(self)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def load_departments(self):
        """Load department data from database into combobox"""
        query = "SELECT DEP_NAME FROM DEPARTMENT ORDER BY DEP_NAME"
        departments = db.execute_query(query)
        
        if departments:
            self.department.combobox['values'] = [dept['DEP_NAME'] for dept in departments]

    def load_staff_data(self):
        """Load staff data from database into treeview"""
        query = """
        SELECT e.E_ID, e.E_Name, 
               CASE 
                   WHEN d.D_ID IS NOT NULL THEN 'Doctor'
                   WHEN n.N_ID IS NOT NULL THEN 'Nurse'
                   ELSE 'Employee'
               END as role,
               dep.DEP_NAME, e.E_phoneno, e.E_Salary
        FROM EMPLOYEE e
        LEFT JOIN DEPARTMENT dep ON e.DEP_ID = dep.DEP_ID
        LEFT JOIN DOCTOR d ON e.E_ID = d.D_ID
        LEFT JOIN NURSE n ON e.E_ID = n.N_ID
        ORDER BY e.E_ID
        """
        staff = db.execute_query(query)
        
        if staff is not None:
            self.staff_tree.delete(*self.staff_tree.get_children())
            for member in staff:
                self.staff_tree.insert("", tk.END, values=(
                    member["E_ID"],
                    member["E_NAME"],
                    member["ROLE"],
                    member["DEP_NAME"],
                    member["E_PHONENO"],
                    member["E_SALARY"]
                ))
            self.status_bar.set_status(f"Loaded {len(staff)} staff members")

    def search_staff(self):
        """Search staff by name or ID"""
        search_term = self.search_entry.get()
        if not search_term:
            self.load_staff_data()
            return
        
        query = """
        SELECT e.E_ID, e.E_Name, 
               CASE 
                   WHEN d.D_ID IS NOT NULL THEN 'Doctor'
                   WHEN n.N_ID IS NOT NULL THEN 'Nurse'
                   ELSE 'Employee'
               END as role,
               dep.DEP_NAME, e.E_phoneno, e.E_Salary
        FROM EMPLOYEE e
        LEFT JOIN DEPARTMENT dep ON e.DEP_ID = dep.DEP_ID
        LEFT JOIN DOCTOR d ON e.E_ID = d.D_ID
        LEFT JOIN NURSE n ON e.E_ID = n.N_ID
        WHERE e.E_Name LIKE :search OR e.E_ID = :id
        ORDER BY e.E_ID
        """
        
        try:
            # Try to convert search term to integer for ID search
            staff_id = int(search_term)
            params = {"search": f"%{search_term}%", "id": staff_id}
        except ValueError:
            params = {"search": f"%{search_term}%", "id": -1}
        
        staff = db.execute_query(query, params)
        
        if staff is not None:
            self.staff_tree.delete(*self.staff_tree.get_children())
            for member in staff:
                self.staff_tree.insert("", tk.END, values=(
                    member["E_ID"],
                    member["E_NAME"],
                    member["ROLE"],
                    member["DEP_NAME"],
                    member["E_PHONENO"],
                    member["E_SALARY"]
                ))
            self.status_bar.set_status(f"Found {len(staff)} matching staff members")

    def on_staff_select(self, event):
        """When a staff member is selected from the treeview, load their details"""
        selected_item = self.staff_tree.selection()
        if not selected_item:
            return
            
        staff_id = self.staff_tree.item(selected_item)["values"][0]
        self.load_staff_details(staff_id)

    def load_staff_details(self, staff_id: int):
        """Load detailed information for a specific staff member"""
        # Get employee basic info
        query = """
        SELECT e.E_ID, e.E_Name, e.E_gender, e.E_address, 
               e.E_phoneno, e.E_Salary, e.E_qualification,
               dep.DEP_NAME,
               CASE 
                   WHEN d.D_ID IS NOT NULL THEN 'Doctor'
                   WHEN n.N_ID IS NOT NULL THEN 'Nurse'
                   ELSE 'Employee'
               END as role
        FROM EMPLOYEE e
        LEFT JOIN DEPARTMENT dep ON e.DEP_ID = dep.DEP_ID
        LEFT JOIN DOCTOR d ON e.E_ID = d.D_ID
        LEFT JOIN NURSE n ON e.E_ID = n.N_ID
        WHERE e.E_ID = :id
        """
        staff = db.execute_query(query, {"id": staff_id})
        
        if staff and len(staff) == 1:
            staff = staff[0]
            self.staff_id.set(staff["E_ID"])
            self.staff_name.set(staff["E_NAME"])
            self.gender.set(staff["E_GENDER"])
            self.address.set(staff["E_ADDRESS"])
            self.phone.set(staff["E_PHONENO"])
            self.department.set(staff["DEP_NAME"])
            self.salary.set(staff["E_SALARY"])
            self.qualification.set(staff["E_QUALIFICATION"])
            self.role_var.set(staff["ROLE"])
            
            self.status_bar.set_status(f"Loaded details for staff ID: {staff_id}")

    def save_staff(self):
        """Save or update staff information"""
        staff_id = self.staff_id.get()
        name = self.staff_name.get()
        gender = self.gender.get()
        address = self.address.get()
        phone = self.phone.get()
        department = self.department.get()
        salary = self.salary.get()
        qualification = self.qualification.get()
        role = self.role_var.get()
        
        # Validate required fields
        if not name or not gender or not department:
            messagebox.showerror("Error", "Name, Gender, and Department are required fields")
            return
        
        # Get department ID
        dept_query = "SELECT DEP_ID FROM DEPARTMENT WHERE DEP_NAME = :name"
        dept_result = db.execute_query(dept_query, {"name": department})
        if not dept_result:
            messagebox.showerror("Error", "Invalid department selected")
            return
        dept_id = dept_result[0]["DEP_ID"]
        
        if staff_id:  # Update existing staff
            # Update employee record
            query = """
            UPDATE EMPLOYEE
            SET E_Name = :name,
                E_gender = :gender,
                E_address = :address,
                E_phoneno = :phone,
                DEP_ID = :dept_id,
                E_Salary = :salary,
                E_qualification = :qualification
            WHERE E_ID = :id
            """
            params = {
                "id": staff_id,
                "name": name,
                "gender": gender,
                "address": address,
                "phone": phone,
                "dept_id": dept_id,
                "salary": salary,
                "qualification": qualification
            }
            
            result = db.execute_query(query, params, commit=True)
            
            if result is not None:
                # Handle role-specific updates
                if role == "Doctor":
                    # Check if already a doctor
                    check_query = "SELECT 1 FROM DOCTOR WHERE D_ID = :id"
                    exists = db.execute_query(check_query, {"id": staff_id})
                    
                    if not exists:
                        # Insert into doctor table
                        insert_query = "INSERT INTO DOCTOR (D_ID, D_name, DEP_ID) VALUES (:id, :name, :dept_id)"
                        db.execute_query(insert_query, {"id": staff_id, "name": name, "dept_id": dept_id}, commit=True)
                elif role == "Nurse":
                    # Similar logic for nurse
                    check_query = "SELECT 1 FROM NURSE WHERE N_ID = :id"
                    exists = db.execute_query(check_query, {"id": staff_id})
                    
                    if not exists:
                        # Insert into nurse table
                        insert_query = "INSERT INTO NURSE (N_ID, N_Name) VALUES (:id, :name)"
                        db.execute_query(insert_query, {"id": staff_id, "name": name}, commit=True)
                
                messagebox.showinfo("Success", "Staff information updated successfully")
                self.load_staff_data()
        else:  # Insert new staff
            # Get next employee ID
            query = "SELECT employee_id_seq.NEXTVAL FROM DUAL"
            next_id = db.execute_query(query)[0]["NEXTVAL"]
            
            # Insert into employee table
            query = """
            INSERT INTO EMPLOYEE (
                E_ID, E_Name, E_gender, E_address, 
                E_phoneno, DEP_ID, E_Salary, E_qualification
            )
            VALUES (
                :id, :name, :gender, :address, 
                :phone, :dept_id, :salary, :qualification
            )
            """
            params = {
                "id": next_id,
                "name": name,
                "gender": gender,
                "address": address,
                "phone": phone,
                "dept_id": dept_id,
                "salary": salary,
                "qualification": qualification
            }
            
            result = db.execute_query(query, params, commit=True)
            
            if result is not None:
                # Handle role-specific inserts
                if role == "Doctor":
                    insert_query = "INSERT INTO DOCTOR (D_ID, D_name, DEP_ID) VALUES (:id, :name, :dept_id)"
                    db.execute_query(insert_query, {"id": next_id, "name": name, "dept_id": dept_id}, commit=True)
                elif role == "Nurse":
                    insert_query = "INSERT INTO NURSE (N_ID, N_Name) VALUES (:id, :name)"
                    db.execute_query(insert_query, {"id": next_id, "name": name}, commit=True)
                
                messagebox.showinfo("Success", f"New staff member added with ID: {next_id}")
                self.reset_form()
                self.load_staff_data()

    def delete_staff(self):
        """Delete the selected staff member"""
        staff_id = self.staff_id.get()
        if not staff_id:
            messagebox.showwarning("Warning", "No staff member selected to delete")
            return
            
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete staff ID: {staff_id}?\nThis action cannot be undone."
        )
        
        if confirm:
            # First delete from role-specific tables if exists
            role = self.role_var.get()
            if role == "Doctor":
                db.execute_query("DELETE FROM DOCTOR WHERE D_ID = :id", {"id": staff_id}, commit=True)
            elif role == "Nurse":
                db.execute_query("DELETE FROM NURSE WHERE N_ID = :id", {"id": staff_id}, commit=True)
            
            # Then delete from employee table
            query = "DELETE FROM EMPLOYEE WHERE E_ID = :id"
            result = db.execute_query(query, {"id": staff_id}, commit=True)
            
            if result is not None:
                messagebox.showinfo("Success", "Staff member deleted successfully")
                self.reset_form()
                self.load_staff_data()

    def reset_form(self):
        """Reset all form fields"""
        self.staff_id.clear()
        self.staff_name.clear()
        self.gender.clear()
        self.address.clear()
        self.phone.clear()
        self.department.clear()
        self.salary.clear()
        self.qualification.clear()
        self.role_var.set("Employee")
        self.status_bar.set_status("Ready")