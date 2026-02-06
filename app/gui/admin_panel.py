"""
Admin Panel Module
Manages sections, time slots, cameras, and users
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


class AdminPanel:
    """Admin panel interface for system management"""
    
    def __init__(self, root, db_manager, auth_manager, config, on_back):
        self.root = root
        self.db = db_manager
        self.auth = auth_manager
        self.config = config
        self.on_back = on_back
        self.current_section = None
        self.nav_buttons = {}
    
    def show(self):
        """Display admin panel"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title bar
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
        
        title_label = tk.Label(top_bar, text="Admin Panel", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        user = self.auth.get_current_user()
        user_info = tk.Label(top_bar, 
                            text=f"{user['username']} • ADMIN", 
                            font=('Segoe UI', 10), 
                            fg='#b8d4f1', bg='#1e3a5f')
        user_info.pack(side='right')
        
        # Main container with sidebar and content
        main_container = tk.Frame(self.root, bg='#f5f7fa')
        main_container.pack(fill='both', expand=True)
        
        # Left sidebar for navigation
        sidebar = tk.Frame(main_container, bg='#2c3e50', width=250)
        sidebar.pack(side='left', fill='y', padx=0, pady=0)
        sidebar.pack_propagate(False)
        
        # Sidebar header
        sidebar_header = tk.Label(sidebar, text="Menu", 
                                 font=('Segoe UI', 14, 'bold'),
                                 fg='#ecf0f1', bg='#2c3e50', pady=20)
        sidebar_header.pack(fill='x', padx=20, pady=(20, 10))
        
        # Navigation buttons
        nav_items = [
            ('sections', '📚 Manage Sections', self._show_sections_view),
            ('timeslots', '🕐 Manage Time Slots', self._show_timeslots_view),
            ('cameras', '📹 Manage Cameras', self._show_cameras_view),
            ('users', '👥 Manage Users', self._show_users_view),
        ]
        
        for key, label, command in nav_items:
            btn = tk.Button(sidebar, text=label, 
                          font=('Segoe UI', 11),
                          bg='#2c3e50', fg='#ecf0f1',
                          activebackground='#34495e',
                          activeforeground='#ffffff',
                          relief='flat', cursor='hand2',
                          anchor='w', padx=25, pady=15,
                          command=command)
            btn.pack(fill='x', padx=10, pady=2)
            self.nav_buttons[key] = btn
        
        # Content area
        self.content_area = tk.Frame(main_container, bg='white')
        self.content_area.pack(side='left', fill='both', expand=True)
        
        # Show first section by default
        self._show_sections_view()
    
    def _highlight_nav_button(self, active_key):
        """Highlight active navigation button"""
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(bg='#34495e', fg='#ffffff')
            else:
                btn.configure(bg='#2c3e50', fg='#ecf0f1')
    
    def _show_sections_view(self):
        """Show sections management view"""
        self._clear_content()
        self._highlight_nav_button('sections')
        self.current_section = 'sections'
        self._create_sections_tab(self.content_area)
    
    def _show_timeslots_view(self):
        """Show time slots management view"""
        self._clear_content()
        self._highlight_nav_button('timeslots')
        self.current_section = 'timeslots'
        self._create_timeslots_tab(self.content_area)
    
    def _show_cameras_view(self):
        """Show cameras management view"""
        self._clear_content()
        self._highlight_nav_button('cameras')
        self.current_section = 'cameras'
        self._create_cameras_tab(self.content_area)
    
    def _show_users_view(self):
        """Show users management view"""
        self._clear_content()
        self._highlight_nav_button('users')
        self.current_section = 'users'
        self._create_users_tab(self.content_area)
    
    def _clear_content(self):
        """Clear the content area"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def _create_sections_tab(self, parent):
        """Create sections management tab"""
        # Container with padding
        container = tk.Frame(parent, bg='white')
        container.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Page title
        page_title = tk.Label(container, text="Manage Sections", 
                            font=('Segoe UI', 18, 'bold'),
                            bg='white', fg='#2c3e50')
        page_title.pack(anchor='w', pady=(0, 20))
        
        # Add section frame
        add_frame = tk.LabelFrame(container, text="➕ Add New Section", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='white', fg='#34495e',
                                 padx=20, pady=20)
        add_frame.pack(pady=(0, 20), fill='x')
        
        # Input grid
        input_container = tk.Frame(add_frame, bg='white')
        input_container.pack(fill='x')
        
        # Section name
        tk.Label(input_container, text="Section Name (e.g., 8CS-B):", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        section_name_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=15)
        section_name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Department
        tk.Label(input_container, text="Department:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(input_container, textvariable=dept_var, 
                                 values=list(self.config['departments'].keys()),
                                 state='readonly', width=10, font=('Segoe UI', 9))
        dept_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Semester
        tk.Label(input_container, text="Semester:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        semester_var = tk.StringVar()
        semester_combo = ttk.Combobox(input_container, textvariable=semester_var, 
                                     values=[str(i) for i in range(1, 9)],
                                     state='readonly', width=5, font=('Segoe UI', 9))
        semester_combo.grid(row=0, column=5, pady=5, padx=5)
        
        # Add button
        def add_section():
            name = section_name_entry.get().strip()
            dept = dept_var.get()
            sem = semester_var.get()
            
            if not all([name, dept, sem]):
                messagebox.showerror("Error", "Please fill all fields!")
                return
            
            try:
                self.db.add_section(name, dept, int(sem))
                section_name_entry.delete(0, tk.END)
                refresh_sections_list()
                messagebox.showinfo("Success", f"Section {name} added successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"Section {name} already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(input_container, text="Add Section", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#00b894', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=add_section).grid(row=0, column=6, pady=5, padx=10)
        
        # List frame
        list_frame = tk.LabelFrame(container, text="📋 Existing Sections", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='white', fg='#34495e',
                                  padx=20, pady=20)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview for sections
        columns = ('ID', 'Name', 'Department', 'Semester', 'Camera')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.pack(side='left', fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        def refresh_sections_list():
            for item in tree.get_children():
                tree.delete(item)
            
            sections = self.db.get_all_sections()
            for row in sections:
                tree.insert('', 'end', values=row)
        
        refresh_sections_list()
        
        # Delete button
        def delete_section():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select a section to delete!")
                return
            
            item = tree.item(selected[0])
            section_id = item['values'][0]
            section_name = item['values'][1]
            
            if messagebox.askyesno("Confirm", f"Delete section {section_name}?"):
                try:
                    self.db.delete_section(section_id)
                    refresh_sections_list()
                    messagebox.showinfo("Success", f"Section {section_name} deleted successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        button_frame = tk.Frame(list_frame, bg='white')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="🗑️ Delete Selected", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#d63031', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=delete_section).pack()
    
    
    def _create_timeslots_tab(self, parent):
        """Create time slots management tab"""
        # Container with padding
        container = tk.Frame(parent, bg='white')
        container.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Page title
        page_title = tk.Label(container, text="Manage Time Slots", 
                            font=('Segoe UI', 18, 'bold'),
                            bg='white', fg='#2c3e50')
        page_title.pack(anchor='w', pady=(0, 20))
        
        # Add time slot frame
        add_frame = tk.LabelFrame(container, text="➕ Add Time Slot", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='white', fg='#34495e',
                                 padx=20, pady=20)
        add_frame.pack(pady=(0, 20), fill='x')
        
        # Get sections for dropdown
        section_dict = self.db.get_sections_dict()
        
        # Input grid
        input_container = tk.Frame(add_frame, bg='white')
        input_container.pack(fill='x')
        
        # Section
        tk.Label(input_container, text="Section:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        section_var = tk.StringVar()
        section_combo = ttk.Combobox(input_container, textvariable=section_var, 
                                    values=list(section_dict.keys()),
                                    state='readonly', width=12, font=('Segoe UI', 9))
        section_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Day
        tk.Label(input_container, text="Day:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        day_var = tk.StringVar()
        day_combo = ttk.Combobox(input_container, textvariable=day_var, 
                               values=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
                               state='readonly', width=10, font=('Segoe UI', 9))
        day_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Start time
        tk.Label(input_container, text="Start (HH:MM):", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        start_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=8)
        start_entry.grid(row=0, column=5, pady=5, padx=5)
        
        # End time
        tk.Label(input_container, text="End (HH:MM):", 
                font=('Segoe UI', 10), bg='white').grid(row=1, column=0, sticky='w', pady=5, padx=5)
        end_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=8)
        end_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Subject
        tk.Label(input_container, text="Subject:", 
                font=('Segoe UI', 10), bg='white').grid(row=1, column=2, sticky='w', pady=5, padx=5)
        subject_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=15)
        subject_entry.grid(row=1, column=3, pady=5, padx=5)
        
        def add_timeslot():
            section_name = section_var.get()
            day = day_var.get()
            start = start_entry.get().strip()
            end = end_entry.get().strip()
            subject = subject_entry.get().strip()
            
            if not all([section_name, day, start, end]):
                messagebox.showerror("Error", "Please fill required fields!")
                return
            
            try:
                section_id = section_dict[section_name]
                self.db.add_time_slot(section_id, day, start, end, subject)
                start_entry.delete(0, tk.END)
                end_entry.delete(0, tk.END)
                subject_entry.delete(0, tk.END)
                refresh_timeslots_list()
                messagebox.showinfo("Success", "Time slot added successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(input_container, text="Add Time Slot", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#00b894', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=add_timeslot).grid(row=1, column=4, pady=5, padx=10, columnspan=2)
        
        # List frame
        list_frame = tk.LabelFrame(container, text="📋 Existing Time Slots", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='white', fg='#34495e',
                                  padx=20, pady=20)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview
        columns = ('ID', 'Section', 'Day', 'Start', 'End', 'Subject')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        def refresh_timeslots_list():
            for item in tree.get_children():
                tree.delete(item)
            
            slots = self.db.get_all_time_slots()
            for row in slots:
                tree.insert('', 'end', values=row)
        
        refresh_timeslots_list()
        
        def delete_timeslot():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select a time slot to delete!")
                return
            
            item = tree.item(selected[0])
            slot_id = item['values'][0]
            
            if messagebox.askyesno("Confirm", "Delete this time slot?"):
                try:
                    self.db.delete_time_slot(slot_id)
                    refresh_timeslots_list()
                    messagebox.showinfo("Success", "Time slot deleted successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        button_frame = tk.Frame(list_frame, bg='white')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="🗑️ Delete Selected", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#d63031', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=delete_timeslot).pack()
    
    
    def _create_cameras_tab(self, parent):
        """Create cameras management tab"""
        # Container with padding
        container = tk.Frame(parent, bg='white')
        container.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Page title
        page_title = tk.Label(container, text="Manage Cameras", 
                            font=('Segoe UI', 18, 'bold'),
                            bg='white', fg='#2c3e50')
        page_title.pack(anchor='w', pady=(0, 20))
        
        # Add camera frame
        add_frame = tk.LabelFrame(container, text="➕ Add/Configure Camera", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='white', fg='#34495e',
                                 padx=20, pady=20)
        add_frame.pack(pady=(0, 20), fill='x')
        
        # Get sections
        section_dict = self.db.get_sections_dict()
        
        # Input grid
        input_container = tk.Frame(add_frame, bg='white')
        input_container.pack(fill='x')
        
        # Camera index
        tk.Label(input_container, text="Camera Index:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        camera_idx_var = tk.StringVar()
        camera_idx_combo = ttk.Combobox(input_container, textvariable=camera_idx_var, 
                                       values=['0', '1'],
                                       state='readonly', width=5, font=('Segoe UI', 9))
        camera_idx_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Section
        tk.Label(input_container, text="Assigned Section:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        cam_section_var = tk.StringVar()
        cam_section_combo = ttk.Combobox(input_container, textvariable=cam_section_var, 
                                        values=list(section_dict.keys()),
                                        state='readonly', width=12, font=('Segoe UI', 9))
        cam_section_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Location
        tk.Label(input_container, text="Location:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        location_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=15)
        location_entry.grid(row=0, column=5, pady=5, padx=5)
        
        def add_camera():
            cam_idx = camera_idx_var.get()
            section_name = cam_section_var.get()
            location = location_entry.get().strip()
            
            if not all([cam_idx, section_name, location]):
                messagebox.showerror("Error", "Please fill all fields!")
                return
            
            try:
                section_id = section_dict[section_name]
                self.db.add_camera(int(cam_idx), section_id, location)
                location_entry.delete(0, tk.END)
                refresh_cameras_list()
                messagebox.showinfo("Success", "Camera added successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(input_container, text="Add Camera", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#00b894', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=add_camera).grid(row=0, column=6, pady=5, padx=10)
        
        # List frame
        list_frame = tk.LabelFrame(container, text="📋 Configured Cameras", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='white', fg='#34495e',
                                  padx=20, pady=20)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview
        columns = ('ID', 'Camera Index', 'Section', 'Location', 'Status')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        def refresh_cameras_list():
            for item in tree.get_children():
                tree.delete(item)
            
            cameras = self.db.get_all_cameras()
            for row in cameras:
                tree.insert('', 'end', values=row)
        
        refresh_cameras_list()
        
        def delete_camera():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select a camera to delete!")
                return
            
            item = tree.item(selected[0])
            cam_id = item['values'][0]
            
            if messagebox.askyesno("Confirm", "Delete this camera?"):
                try:
                    self.db.delete_camera(cam_id)
                    refresh_cameras_list()
                    messagebox.showinfo("Success", "Camera deleted successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        button_frame = tk.Frame(list_frame, bg='white')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="🗑️ Delete Selected", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#d63031', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=delete_camera).pack()
    
    
    def _create_users_tab(self, parent):
        """Create users management tab"""
        # Container with padding
        container = tk.Frame(parent, bg='white')
        container.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Page title
        page_title = tk.Label(container, text="Manage Users", 
                            font=('Segoe UI', 18, 'bold'),
                            bg='white', fg='#2c3e50')
        page_title.pack(anchor='w', pady=(0, 20))
        
        # Add user frame
        add_frame = tk.LabelFrame(container, text="➕ Add New User", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='white', fg='#34495e',
                                 padx=20, pady=20)
        add_frame.pack(pady=(0, 20), fill='x')
        
        # Input grid
        input_container = tk.Frame(add_frame, bg='white')
        input_container.pack(fill='x')
        
        # Username
        tk.Label(input_container, text="Username:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        username_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=12)
        username_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Password
        tk.Label(input_container, text="Password:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        user_password_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=12, show='●')
        user_password_entry.grid(row=0, column=3, pady=5, padx=5)
        
        # Email
        tk.Label(input_container, text="Email:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        email_entry = tk.Entry(input_container, font=('Segoe UI', 10), width=20)
        email_entry.grid(row=0, column=5, pady=5, padx=5)
        
        # Role
        tk.Label(input_container, text="Role:", 
                font=('Segoe UI', 10), bg='white').grid(row=1, column=0, sticky='w', pady=5, padx=5)
        role_var = tk.StringVar()
        role_combo = ttk.Combobox(input_container, textvariable=role_var, 
                                 values=['admin', 'hod', 'dy_hod'],
                                 state='readonly', width=10, font=('Segoe UI', 9))
        role_combo.grid(row=1, column=1, pady=5, padx=5)
        
        # Department
        tk.Label(input_container, text="Department:", 
                font=('Segoe UI', 10), bg='white').grid(row=1, column=2, sticky='w', pady=5, padx=5)
        user_dept_var = tk.StringVar()
        user_dept_combo = ttk.Combobox(input_container, textvariable=user_dept_var, 
                                      values=['ALL'] + list(self.config['departments'].keys()),
                                      state='readonly', width=10, font=('Segoe UI', 9))
        user_dept_combo.grid(row=1, column=3, pady=5, padx=5)
        
        def add_user():
            username = username_entry.get().strip()
            password = user_password_entry.get().strip()
            email = email_entry.get().strip()
            role = role_var.get()
            dept = user_dept_var.get()
            
            if not all([username, password, role, dept]):
                messagebox.showerror("Error", "Please fill all required fields!")
                return
            
            try:
                password_hash = self.auth.hash_password(password)
                self.db.add_user(username, password_hash, email, role, dept)
                username_entry.delete(0, tk.END)
                user_password_entry.delete(0, tk.END)
                email_entry.delete(0, tk.END)
                refresh_users_list()
                messagebox.showinfo("Success", f"User {username} added successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"Username {username} already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(input_container, text="Add User", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#00b894', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=add_user).grid(row=1, column=4, pady=5, padx=10, columnspan=2)
        
        # List frame
        list_frame = tk.LabelFrame(container, text="📋 Existing Users", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='white', fg='#34495e',
                                  padx=20, pady=20)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview
        columns = ('ID', 'Username', 'Email', 'Role', 'Department')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        def refresh_users_list():
            for item in tree.get_children():
                tree.delete(item)
            
            users = self.db.get_all_users()
            for row in users:
                tree.insert('', 'end', values=row)
        
        refresh_users_list()
        
        def delete_user():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select a user to delete!")
                return
            
            item = tree.item(selected[0])
            user_id = item['values'][0]
            username = item['values'][1]
            
            current_user = self.auth.get_current_user()
            if username == current_user['username']:
                messagebox.showerror("Error", "Cannot delete your own account!")
                return
            
            if messagebox.askyesno("Confirm", f"Delete user {username}?"):
                try:
                    self.db.delete_user(user_id)
                    refresh_users_list()
                    messagebox.showinfo("Success", f"User {username} deleted successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        button_frame = tk.Frame(list_frame, bg='white')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="🗑️ Delete Selected", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#d63031', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=delete_user).pack()
