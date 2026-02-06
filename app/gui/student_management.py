"""
Student Management Module
Handles student registration, face capture, and model training
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import cv2
import numpy as np
import os
import sqlite3
import csv


class StudentManagement:
    """Student management interface"""
    
    def __init__(self, root, db_manager, face_rec_manager, validators, config, on_back):
        self.root = root
        self.db = db_manager
        self.face_rec = face_rec_manager
        self.validators = validators
        self.config = config
        self.on_back = on_back
        
        # Current student data
        self.current_student = ""
        self.current_reg_no = ""
        self.current_section_id = None
        self.captured_images = 0
        
        # UI elements
        self.student_name_entry = None
        self.reg_no_entry = None
        self.student_section_var = None
        self.section_dict = {}
        self.counter_label = None
        self.capture_btn = None
        self.train_btn = None
    
    def show_add_student(self):
        """Show enhanced add student interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        # Back button on left
        back_btn = tk.Button(top_bar, text="← Back", 
                           font=('Segoe UI', 10, 'bold'),
                           bg='#34495e', fg='white',
                           relief='flat', cursor='hand2',
                           activebackground='#2c3e50',
                           padx=15, pady=5,
                           command=self.on_back)
        back_btn.pack(side='left', padx=(0, 20))
        
        title_label = tk.Label(top_bar, text="Add Student", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        # Bulk upload button
        bulk_btn = tk.Button(top_bar, text="📤 Bulk Upload CSV", 
                           font=('Segoe UI', 10, 'bold'),
                           bg='#27ae60', fg='white',
                           relief='flat', cursor='hand2',
                           activebackground='#229954',
                           padx=15, pady=5,
                           command=self.show_bulk_upload)
        bulk_btn.pack(side='right', padx=(20, 0))
        
        subtitle_label = tk.Label(top_bar, text="Enter details and capture face data", 
                                font=('Segoe UI', 10), 
                                fg='#b8d4f1', bg='#1e3a5f')
        subtitle_label.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Form card
        form_card = tk.Frame(content_frame, bg='#ffffff', relief='flat', bd=0,
                            highlightbackground='#e0e0e0', highlightthickness=1)
        form_card.pack(pady=40, padx=100)
        
        # Icon
        icon_label = tk.Label(form_card, text="👤", 
                            font=('Segoe UI', 50), 
                            bg='#ffffff')
        icon_label.pack(pady=(30, 20))
        
        # Form frame
        form_frame = tk.Frame(form_card, bg='#ffffff')
        form_frame.pack(pady=20, padx=40)
        
        # Name
        tk.Label(form_frame, text="Student Name", 
                font=('Segoe UI', 11, 'bold'), 
                bg='#ffffff', fg='#2c3e50').grid(row=0, column=0, sticky='w', pady=(10, 5), padx=5)
        self.student_name_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, 
                                          relief='solid', bd=1, highlightthickness=2,
                                          highlightbackground='#e0e0e0', highlightcolor='#1e3a5f')
        self.student_name_entry.grid(row=1, column=0, pady=(0, 10), padx=5, ipady=5)
        
        # Registration Number
        tk.Label(form_frame, text="Registration Number", 
                font=('Segoe UI', 11, 'bold'), 
                bg='#ffffff', fg='#2c3e50').grid(row=2, column=0, sticky='w', pady=(10, 5), padx=5)
        self.reg_no_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, 
                                     relief='solid', bd=1, highlightthickness=2,
                                     highlightbackground='#e0e0e0', highlightcolor='#1e3a5f')
        self.reg_no_entry.grid(row=3, column=0, pady=(0, 5), padx=5, ipady=5)
        
        # Example label
        tk.Label(form_frame, text="(e.g., PIET22cs063)", 
                font=('Segoe UI', 9), 
                bg='#ffffff', fg='#7f8c8d').grid(row=4, column=0, sticky='w', padx=5)
        
        # Section
        tk.Label(form_frame, text="Section", 
                font=('Segoe UI', 11, 'bold'), 
                bg='#ffffff', fg='#2c3e50').grid(row=5, column=0, sticky='w', pady=(10, 5), padx=5)
        
        # Get sections from database
        self.section_dict = self.db.get_sections_dict()
        
        self.student_section_var = tk.StringVar()
        section_combo = ttk.Combobox(form_frame, textvariable=self.student_section_var,
                                    values=list(self.section_dict.keys()),
                                    state='readonly',
                                    font=('Segoe UI', 10), width=28)
        section_combo.grid(row=6, column=0, pady=(0, 10), padx=5, ipady=5)
        
        if not self.section_dict:
            tk.Label(form_frame, text="⚠ No sections found! Add sections in Admin Panel first.", 
                    font=('Segoe UI', 9, 'bold'), 
                    bg='#ffffff', fg='#d63031').grid(row=7, column=0, pady=10)
        
        # Button frame
        btn_frame = tk.Frame(form_card, bg='#ffffff')
        btn_frame.pack(pady=(10, 30))
        
        # Cancel button
        cancel_btn = tk.Button(btn_frame, text="Cancel", 
                             font=('Segoe UI', 11),
                             bg='#b2bec3', fg='#2d3436',
                             width=12, height=2,
                             relief='flat', cursor='hand2',
                             activebackground='#a1acb3',
                             command=self.on_back)
        cancel_btn.pack(side='left', padx=10)
        
        # Next button
        next_btn = tk.Button(btn_frame, text="Next →", 
                           font=('Segoe UI', 11, 'bold'),
                           bg='#1e3a5f', fg='white',
                           width=12, height=2,
                           relief='flat', cursor='hand2',
                           activebackground='#2c5282',
                           command=self._proceed_to_capture)
        next_btn.pack(side='right', padx=10)
    
    def _proceed_to_capture(self):
        """Proceed to capture with validation"""
        name = self.student_name_entry.get().strip()
        reg_no = self.reg_no_entry.get().strip().upper()
        section = self.student_section_var.get()
        
        if not all([name, reg_no, section]):
            messagebox.showerror("Error", "Please fill all fields!")
            return
        
        # Validate registration number format
        if not self.validators.validate_registration_no(reg_no, self.config['system']['college_name']):
            messagebox.showerror("Error", "Invalid registration number format!\nFormat: PIET22cs063")
            return
        
        # Check if registration number already exists
        if self.db.check_registration_exists(reg_no):
            messagebox.showerror("Error", f"Registration number {reg_no} already exists!")
            return
        
        self.current_student = name
        self.current_reg_no = reg_no
        self.current_section_id = self.section_dict[section]
        self.captured_images = 0
        self._show_capture_interface()
    
    def _show_capture_interface(self):
        """Show capture data and train classifier interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        title_label = tk.Label(top_bar, text="Capture Face Data", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        subtitle_label = tk.Label(top_bar, 
                                text=f"{self.current_student} • {self.current_reg_no}", 
                                font=('Segoe UI', 10), 
                                fg='#b8d4f1', bg='#1e3a5f')
        subtitle_label.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Info card
        info_card = tk.Frame(content_frame, bg='#ffffff', relief='flat', bd=0,
                            highlightbackground='#e0e0e0', highlightthickness=1)
        info_card.pack(pady=40, padx=100)
        
        # Icon
        icon_label = tk.Label(info_card, text="📷", 
                            font=('Segoe UI', 60), 
                            bg='#ffffff')
        icon_label.pack(pady=(30, 10))
        
        # Title
        title = tk.Label(info_card, text="Face Data Capture", 
                       font=('Segoe UI', 18, 'bold'), 
                       bg='#ffffff', fg='#2c3e50')
        title.pack(pady=(10, 5))
        
        # Counter
        self.counter_label = tk.Label(info_card, 
                                    text=f"Images captured: {self.captured_images} / 30", 
                                    font=('Segoe UI', 12), 
                                    bg='#ffffff', fg='#7f8c8d')
        self.counter_label.pack(pady=10)
        
        # Instructions
        instructions = tk.Label(info_card, 
                              text="Position your face in front of the camera\nPress ESC to stop capture early", 
                              font=('Segoe UI', 9), 
                              bg='#ffffff', fg='#95a5a6',
                              justify='center')
        instructions.pack(pady=10)
        
        # Button frame
        btn_frame = tk.Frame(info_card, bg='#ffffff')
        btn_frame.pack(pady=(20, 30))
        
        # Capture button
        self.capture_btn = tk.Button(btn_frame, text="📸 Capture Face Data", 
                                   font=('Segoe UI', 11, 'bold'),
                                   bg='#1e3a5f', fg='white',
                                   width=20, height=2,
                                   relief='flat', cursor='hand2',
                                   activebackground='#2c5282',
                                   command=self._start_capture)
        self.capture_btn.pack(pady=10)
        
        # Train button
        self.train_btn = tk.Button(btn_frame, text="✓ Train Model & Save", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='#00b894', fg='white',
                                 width=20, height=2,
                                 relief='flat', cursor='hand2',
                                 activebackground='#00a383',
                                 command=self._train_model,
                                 state='disabled')
        self.train_btn.pack(pady=10)
    
    def _start_capture(self):
        """Start capturing face data"""
        self.capture_btn.config(state='disabled', text='⏺ Capturing...')
        
        def capture_thread():
            count = self.face_rec.capture_face_images(
                self.current_reg_no, 
                target_images=30,
                callback=self._update_counter
            )
            
            # Enable train button
            self.root.after(0, lambda: self.train_btn.config(state='normal'))
            self.root.after(0, lambda: self.capture_btn.config(state='normal', text='📸 Capture Face Data'))
        
        threading.Thread(target=capture_thread, daemon=True).start()
    
    def _update_counter(self, count):
        """Update image counter"""
        self.captured_images = count
        self.counter_label.config(text=f"Images captured: {self.captured_images} / 30")
    
    def _train_model(self):
        """Train model and save to database"""
        try:
            # Train model
            model_path = self.face_rec.train_model(self.current_reg_no)
            
            # Save to database
            self.db.add_student(self.current_student, self.current_reg_no, 
                              self.current_section_id, model_path)
            
            messagebox.showinfo("Success", f"Student {self.current_student} registered successfully!")
            self.on_back()
        
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"Registration number {self.current_reg_no} already exists!")
        except FileNotFoundError as e:
            messagebox.showerror("Error", str(e))
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Training failed: {str(e)}")
    
    def show_student_list(self):
        """Show list of all students for HOD/dy_hod view"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title bar
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        # Back button
        back_btn = tk.Button(top_bar, text="← Back", 
                           font=('Segoe UI', 10, 'bold'),
                           bg='#34495e', fg='white',
                           relief='flat', cursor='hand2',
                           activebackground='#2c3e50',
                           padx=15, pady=5,
                           command=self.on_back)
        back_btn.pack(side='left', padx=(0, 20))
        
        title_label = tk.Label(top_bar, text="Student Management", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        # Main content
        content_frame = tk.Frame(self.root, bg='white')
        content_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Search and filter section
        search_frame = tk.LabelFrame(content_frame, text="🔍 Search & Filter", 
                                    font=('Segoe UI', 11, 'bold'),
                                    bg='white', fg='#34495e',
                                    padx=20, pady=15)
        search_frame.pack(fill='x', pady=(0, 20))
        
        filter_container = tk.Frame(search_frame, bg='white')
        filter_container.pack(fill='x')
        
        # Search by name/reg no
        tk.Label(filter_container, text="Search:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        search_entry = tk.Entry(filter_container, font=('Segoe UI', 10), width=25)
        search_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Filter by section
        tk.Label(filter_container, text="Section:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        section_var = tk.StringVar(value="All")
        section_dict = self.db.get_sections_dict()
        section_combo = ttk.Combobox(filter_container, textvariable=section_var, 
                                    values=["All"] + list(section_dict.keys()),
                                    state='readonly', width=15, font=('Segoe UI', 9))
        section_combo.grid(row=0, column=3, pady=5, padx=5)
        
        def apply_filter():
            refresh_student_list()
        
        tk.Button(filter_container, text="🔍 Search", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#0984e3', fg='white',
                 relief='flat', cursor='hand2',
                 padx=15, pady=5,
                 command=apply_filter).grid(row=0, column=4, pady=5, padx=10)
        
        # Student list section
        list_frame = tk.LabelFrame(content_frame, text="👥 Registered Students", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='white', fg='#34495e',
                                  padx=20, pady=20)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview for students
        columns = ('Reg No', 'Name', 'Section', 'Department', 'Semester', 'Status')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        # Configure columns
        tree.heading('Reg No', text='Registration No')
        tree.heading('Name', text='Student Name')
        tree.heading('Section', text='Section')
        tree.heading('Department', text='Department')
        tree.heading('Semester', text='Semester')
        tree.heading('Status', text='Status')
        
        tree.column('Reg No', width=120)
        tree.column('Name', width=180)
        tree.column('Section', width=100)
        tree.column('Department', width=100)
        tree.column('Semester', width=80)
        tree.column('Status', width=100)
        
        tree.pack(side='left', fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Stats section (create UI first)
        stats_frame = tk.Frame(list_frame, bg='white')
        stats_frame.pack(pady=10, fill='x')
        
        stats_label = tk.Label(stats_frame, text="", 
                              font=('Segoe UI', 10, 'bold'),
                              bg='white', fg='#2c3e50')
        stats_label.pack()
        
        def update_stats():
            """Update the statistics display"""
            total = len(tree.get_children())
            stats_label.config(text=f"📊 Total Students Displayed: {total}")
        
        def refresh_student_list():
            """Refresh the student list based on filters"""
            # Clear tree
            for item in tree.get_children():
                tree.delete(item)
            
            # Remove any existing no-data labels
            for widget in list_frame.winfo_children():
                if isinstance(widget, tk.Label) and hasattr(widget, 'no_data_marker'):
                    widget.destroy()
            
            search_text = search_entry.get().strip().lower()
            selected_section = section_var.get()
            
            try:
                # Get all students with section info
                query = """
                    SELECT s.registration_no, s.name, sec.name, sec.department_code, sec.semester, 
                           CASE WHEN s.face_encoding IS NOT NULL THEN 'Active' ELSE 'Inactive' END as status
                    FROM students s
                    JOIN sections sec ON s.section_id = sec.id
                    ORDER BY s.name
                """
                
                students = self.db.conn.execute(query).fetchall()
                
                print(f"DEBUG: Found {len(students)} students in database")  # Debug
                
                filtered_count = 0
                for student in students:
                    reg_no, name, section, dept, semester, status = student
                    print(f"DEBUG: Processing {name} ({reg_no}) - Section: {section}")  # Debug
                    
                    # Apply filters
                    if search_text and search_text not in reg_no.lower() and search_text not in name.lower():
                        continue
                    
                    if selected_section != "All" and section != selected_section:
                        continue
                    
                    tree.insert('', 'end', values=(reg_no, name, section, dept, semester, status))
                    filtered_count += 1
                
                print(f"DEBUG: Displayed {filtered_count} students after filtering")  # Debug
                
                # Show message if no students match filter
                if filtered_count == 0:
                    no_data_label = tk.Label(list_frame, 
                                            text="📭 No students found matching your criteria.",
                                            font=('Segoe UI', 12),
                                            bg='white', fg='#7f8c8d',
                                            justify='center')
                    no_data_label.no_data_marker = True
                    no_data_label.place(relx=0.5, rely=0.4, anchor='center')
                
            except Exception as e:
                print(f"DEBUG: Error loading students: {str(e)}")  # Debug
                messagebox.showerror("Error", f"Failed to load students: {str(e)}")
            
            # Update stats
            update_stats()
        
        # Initial load
        refresh_student_list()
        
        # Bind search entry to auto-refresh
        search_entry.bind('<KeyRelease>', lambda e: refresh_student_list())
        section_combo.bind('<<ComboboxSelected>>', lambda e: refresh_student_list())
    
    def show_bulk_upload(self):
        """Show bulk upload interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title bar
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        # Back button
        back_btn = tk.Button(top_bar, text="← Back", 
                           font=('Segoe UI', 10, 'bold'),
                           bg='#34495e', fg='white',
                           relief='flat', cursor='hand2',
                           activebackground='#2c3e50',
                           padx=15, pady=5,
                           command=self.show_add_student)
        back_btn.pack(side='left', padx=(0, 20))
        
        title_label = tk.Label(top_bar, text="Bulk Upload Students", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        # Main content
        content_frame = tk.Frame(self.root, bg='white')
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Instructions
        instructions_frame = tk.LabelFrame(content_frame, text="📋 Instructions", 
                                          font=('Segoe UI', 11, 'bold'),
                                          bg='white', fg='#34495e',
                                          padx=20, pady=15)
        instructions_frame.pack(fill='x', pady=(0, 20))
        
        instructions_text = """1. Download the CSV template below
2. Fill in student details (Name, Registration No, Section, Department, Semester)
3. Save the file and upload it
4. Review validation results
5. Import valid students

Note: Face enrollment will need to be done individually after import."""
        
        tk.Label(instructions_frame, text=instructions_text, 
                font=('Segoe UI', 10), bg='white', fg='#2c3e50',
                justify='left').pack(anchor='w')
        
        # Template download section
        template_frame = tk.LabelFrame(content_frame, text="Step 1: Download Template", 
                                      font=('Segoe UI', 11, 'bold'),
                                      bg='white', fg='#34495e',
                                      padx=20, pady=15)
        template_frame.pack(fill='x', pady=(0, 20))
        
        tk.Button(template_frame, text="📥 Download CSV Template", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#3498db', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=10,
                 command=self._download_template).pack()
        
        # Upload section
        upload_frame = tk.LabelFrame(content_frame, text="Step 2: Upload Filled CSV", 
                                     font=('Segoe UI', 11, 'bold'),
                                     bg='white', fg='#34495e',
                                     padx=20, pady=15)
        upload_frame.pack(fill='x', pady=(0, 20))
        
        self.upload_status_label = tk.Label(upload_frame, text="No file selected", 
                                           font=('Segoe UI', 10),
                                           bg='white', fg='#7f8c8d')
        self.upload_status_label.pack(pady=5)
        
        tk.Button(upload_frame, text="📂 Choose CSV File", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=10,
                 command=self._upload_and_validate_csv).pack()
        
        # Results section
        self.results_frame = tk.LabelFrame(content_frame, text="Validation Results", 
                                          font=('Segoe UI', 11, 'bold'),
                                          bg='white', fg='#34495e',
                                          padx=20, pady=15)
        self.results_frame.pack(fill='both', expand=True)
    
    def _download_template(self):
        """Download CSV template file"""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile="students_template.csv"
            )
            
            if not file_path:
                return
            
            # Create template with headers and example
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Registration No', 'Section', 'Semester'])
                writer.writerow(['John Doe', 'PIET22CS001', '8CS-A', '8'])
                writer.writerow(['Jane Smith', 'PIET22CS002', '8CS-A', '8'])
            
            messagebox.showinfo("Success", f"Template downloaded successfully!\\n\\nSaved to:\\n{file_path}")
            os.startfile(file_path)
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download template:\\n{str(e)}")
    
    def _upload_and_validate_csv(self):
        """Upload and validate CSV file"""
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        self.upload_status_label.config(text=f"Selected: {os.path.basename(file_path)}")
        
        try:
            # Read CSV
            students_data = []
            errors = []
            section_dict = self.db.get_sections_dict()
            
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for idx, row in enumerate(reader, start=2):  # Start from 2 (header is 1)
                    name = row.get('Name', '').strip()
                    reg_no = row.get('Registration No', '').strip()
                    section = row.get('Section', '').strip()
                    semester = row.get('Semester', '').strip()
                    
                    # Validate
                    row_errors = []
                    if not name:
                        row_errors.append("Missing name")
                    if not reg_no:
                        row_errors.append("Missing registration number")
                    elif self.db.check_registration_exists(reg_no):
                        row_errors.append(f"Duplicate reg no: {reg_no}")
                    if not section or section not in section_dict:
                        row_errors.append(f"Invalid section: {section}")
                    if not semester or not semester.isdigit():
                        row_errors.append("Invalid semester")
                    
                    if row_errors:
                        errors.append(f"Row {idx}: {', '.join(row_errors)}")
                    else:
                        students_data.append({
                            'name': name,
                            'reg_no': reg_no,
                            'section': section,
                            'section_id': section_dict[section],
                            'semester': int(semester)
                        })
            
            # Display results
            self._display_validation_results(students_data, errors)
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read CSV:\\n{str(e)}")
    
    def _display_validation_results(self, valid_students, errors):
        """Display validation results"""
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        # Summary
        summary_text = f"✅ Valid Students: {len(valid_students)}\\n❌ Errors: {len(errors)}"
        tk.Label(self.results_frame, text=summary_text, 
                font=('Segoe UI', 11, 'bold'),
                bg='white', fg='#2c3e50',
                justify='left').pack(anchor='w', pady=10)
        
        # Show errors if any
        if errors:
            error_frame = tk.Frame(self.results_frame, bg='#ffe6e6', relief='solid', bd=1)
            error_frame.pack(fill='x', pady=10)
            
            tk.Label(error_frame, text="Errors Found:", 
                    font=('Segoe UI', 10, 'bold'),
                    bg='#ffe6e6', fg='#c0392b').pack(anchor='w', padx=10, pady=5)
            
            error_text = tk.Text(error_frame, height=8, font=('Segoe UI', 9),
                                bg='#ffe6e6', fg='#c0392b', relief='flat')
            error_text.pack(fill='x', padx=10, pady=5)
            error_text.insert('1.0', '\\n'.join(errors))
            error_text.config(state='disabled')
        
        # Show valid students
        if valid_students:
            valid_frame = tk.Frame(self.results_frame, bg='#e6ffe6', relief='solid', bd=1)
            valid_frame.pack(fill='both', expand=True, pady=10)
            
            tk.Label(valid_frame, text="Valid Students to Import:", 
                    font=('Segoe UI', 10, 'bold'),
                    bg='#e6ffe6', fg='#27ae60').pack(anchor='w', padx=10, pady=5)
            
            # Treeview
            columns = ('Name', 'Reg No', 'Section', 'Semester')
            tree = ttk.Treeview(valid_frame, columns=columns, show='headings', height=8)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            for student in valid_students:
                tree.insert('', 'end', values=(
                    student['name'], student['reg_no'], 
                    student['section'], student['semester']
                ))
            
            tree.pack(fill='both', expand=True, padx=10, pady=5)
            
            # Import button
            tk.Button(self.results_frame, text=f"✓ Import {len(valid_students)} Students", 
                     font=('Segoe UI', 11, 'bold'),
                     bg='#27ae60', fg='white',
                     relief='flat', cursor='hand2',
                     padx=30, pady=12,
                     command=lambda: self._import_students(valid_students)).pack(pady=15)
        else:
            tk.Label(self.results_frame, text="No valid students to import", 
                    font=('Segoe UI', 10),
                    bg='white', fg='#7f8c8d').pack(pady=20)
    
    def _import_students(self, students_data):
        """Import validated students into database"""
        try:
            imported = 0
            errors = []
            
            for student in students_data:
                try:
                    # Add student without face encoding initially
                    self.db.conn.execute("""
                        INSERT INTO students (name, registration_no, section_id)
                        VALUES (?, ?, ?)
                    """, (student['name'], student['reg_no'], student['section_id']))
                    
                    imported += 1
                except Exception as e:
                    errors.append(f"{student['reg_no']}: {str(e)}")
            
            self.db.conn.commit()
            
            result_msg = f"Successfully imported {imported} students!"
            if errors:
                result_msg += f"\\n\\n{len(errors)} failed:\\n" + "\\n".join(errors[:5])
            
            messagebox.showinfo("Import Complete", result_msg)
            
            # Go back to add student screen
            self.show_add_student()
        
        except Exception as e:
            messagebox.showerror("Error", f"Import failed:\\n{str(e)}")

