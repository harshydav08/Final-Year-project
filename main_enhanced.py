import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
import cv2
import sqlite3
import numpy as np
import pickle
import os
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime, timedelta, time
from PIL import Image, ImageTk
import threading
import hashlib

class StudentIdentificationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("🎓 Advanced Student Identification System")
        self.root.geometry("1100x780")
        self.root.configure(bg='#1e3a5f')
        self.root.resizable(False, False)
        
        # Load configuration
        self.load_config()
        
        # Initialize database
        self.init_database()
        
        # Variables
        self.camera_active = False
        self.recognition_active = False
        self.captured_images = 0
        self.current_student = ""
        self.current_user = None
        self.current_role = None
        
        # Create unauthorized screenshots folder
        os.makedirs(self.config['system']['unauthorized_screenshot_folder'], exist_ok=True)
        
        # Show login screen
        self.show_login_screen()
        
    def load_config(self):
        """Load configuration from config.json"""
        try:
            with open('config.json', 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            messagebox.showerror("Error", "config.json not found!")
            self.root.quit()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def init_database(self):
        """Initialize SQLite database with enhanced schema"""
        self.conn = sqlite3.connect('students.db')
        self.cursor = self.conn.cursor()
        
        # Create users table for authentication
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL,
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create departments table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                hod_email TEXT,
                dy_hod_email TEXT
            )
        ''')
        
        # Create sections table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                department_code TEXT NOT NULL,
                semester INTEGER NOT NULL,
                camera_id INTEGER,
                FOREIGN KEY (department_code) REFERENCES departments (code)
            )
        ''')
        
        # Create time_slots table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS time_slots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section_id INTEGER NOT NULL,
                day_of_week TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                subject TEXT,
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Enhanced students table with registration number and section
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                registration_no TEXT UNIQUE NOT NULL,
                section_id INTEGER NOT NULL,
                face_encoding BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP,
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Enhanced attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                section_id INTEGER,
                camera_id INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'present',
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Unauthorized access log table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS unauthorized_access (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                registration_no TEXT,
                expected_section TEXT,
                actual_section TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                screenshot_path TEXT,
                email_sent BOOLEAN DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES students (id)
            )
        ''')
        
        # Camera configuration table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cameras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                camera_index INTEGER NOT NULL,
                section_id INTEGER,
                location TEXT,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        self.conn.commit()
        
        # Initialize default admin and departments
        self.init_default_data()
    
    def init_default_data(self):
        """Initialize default admin user and departments"""
        try:
            # Check if admin exists
            self.cursor.execute("SELECT id FROM users WHERE username = ?", 
                              (self.config['default_admin']['username'],))
            if not self.cursor.fetchone():
                # Create default admin
                admin_password = self.hash_password(self.config['default_admin']['password'])
                self.cursor.execute("""
                    INSERT INTO users (username, password, email, role, department) 
                    VALUES (?, ?, ?, 'admin', 'ALL')
                """, (self.config['default_admin']['username'], 
                      admin_password, 
                      self.config['default_admin']['email']))
            
            # Initialize departments from config
            for dept_code, dept_info in self.config['departments'].items():
                self.cursor.execute("SELECT id FROM departments WHERE code = ?", (dept_code,))
                if not self.cursor.fetchone():
                    self.cursor.execute("""
                        INSERT INTO departments (code, name, hod_email, dy_hod_email)
                        VALUES (?, ?, ?, ?)
                    """, (dept_code, dept_info['name'], dept_info['hod_email'], dept_info['dy_hod_email']))
            
            self.conn.commit()
        except Exception as e:
            print(f"Error initializing default data: {e}")
    
    def show_login_screen(self):
        """Show login screen"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=35)
        
        title_label = tk.Label(title_frame, text="🎓 Student Identification System", 
                             font=('Segoe UI', 28, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text="Login to Continue", 
                                font=('Segoe UI', 13), 
                                fg='#b8d4f1', bg='#1e3a5f')
        subtitle_label.pack(pady=(8, 0))
        
        # Login frame
        login_frame = tk.Frame(self.root, bg='#ffffff', relief='flat', bd=0)
        login_frame.pack(pady=45, padx=120, fill='both', expand=True)
        
        # Login icon
        icon_label = tk.Label(login_frame, text="🔐", 
                            font=('Segoe UI', 55), 
                            bg='#ffffff')
        icon_label.pack(pady=25)
        
        # Username
        username_frame = tk.Frame(login_frame, bg='#ffffff')
        username_frame.pack(pady=12)
        
        tk.Label(username_frame, text="Username", 
                font=('Segoe UI', 11, 'bold'), 
                bg='#ffffff', fg='#2c3e50').pack(anchor='w', padx=3)
        
        self.username_entry = tk.Entry(username_frame, font=('Segoe UI', 12), width=28, 
                                      relief='solid', bd=1, highlightthickness=2,
                                      highlightbackground='#e0e0e0', highlightcolor='#1e3a5f')
        self.username_entry.pack(pady=6, ipady=6)
        
        # Password
        password_frame = tk.Frame(login_frame, bg='#ffffff')
        password_frame.pack(pady=12)
        
        tk.Label(password_frame, text="Password", 
                font=('Segoe UI', 11, 'bold'), 
                bg='#ffffff', fg='#2c3e50').pack(anchor='w', padx=3)
        
        self.password_entry = tk.Entry(password_frame, font=('Segoe UI', 12), width=28, 
                                      show='●', relief='solid', bd=1, highlightthickness=2,
                                      highlightbackground='#e0e0e0', highlightcolor='#1e3a5f')
        self.password_entry.pack(pady=6, ipady=6)
        
        # Login button
        login_btn = tk.Button(login_frame, text="Login", 
                            font=('Segoe UI', 12, 'bold'),
                            bg='#1e3a5f', fg='white',
                            width=28, height=2,
                            relief='flat', cursor='hand2',
                            activebackground='#2c5282',
                            command=self.authenticate_user)
        login_btn.pack(pady=25)
        
        # Bind Enter key to login
        self.password_entry.bind('<Return>', lambda e: self.authenticate_user())
        
        # Info label
        info_label = tk.Label(login_frame, 
                            text="Default: admin / admin123", 
                            font=('Segoe UI', 9), 
                            bg='#ffffff', fg='#95a5a6')
        info_label.pack(pady=8)
    
    def authenticate_user(self):
        """Authenticate user credentials"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return
        
        password_hash = self.hash_password(password)
        
        self.cursor.execute("""
            SELECT id, username, role, department FROM users 
            WHERE username = ? AND password = ?
        """, (username, password_hash))
        
        user = self.cursor.fetchone()
        
        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'department': user[3]
            }
            self.current_role = user[2]
            self.create_main_interface()
        else:
            messagebox.showerror("Error", "Invalid username or password!")
    
    def create_main_interface(self):
        """Create the main home page interface based on user role"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title with user info
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        # Top bar with title and user info
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        title_label = tk.Label(top_bar, text="Dashboard", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        user_info_label = tk.Label(top_bar, 
                                  text=f"{self.current_user['username']} • {self.current_role.upper()}", 
                                  font=('Segoe UI', 10), 
                                  fg='#b8d4f1', bg='#1e3a5f')
        user_info_label.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Welcome section
        welcome_frame = tk.Frame(content_frame, bg='#f5f7fa')
        welcome_frame.pack(pady=30)
        
        icon_label = tk.Label(welcome_frame, text="👨‍🎓", 
                            font=('Segoe UI', 50), 
                            bg='#f5f7fa')
        icon_label.pack()
        
        app_title = tk.Label(welcome_frame, text="Student Identification System", 
                           font=('Segoe UI', 18, 'bold'), 
                           bg='#f5f7fa', fg='#2c3e50')
        app_title.pack(pady=(10, 5))
        
        subtitle = tk.Label(welcome_frame, text="Manage students, attendance, and access control", 
                          font=('Segoe UI', 10), 
                          bg='#f5f7fa', fg='#7f8c8d')
        subtitle.pack()
        
        # Cards container
        cards_container = tk.Frame(content_frame, bg='#f5f7fa')
        cards_container.pack(pady=25)
        
        # Create grid of cards
        row1 = tk.Frame(cards_container, bg='#f5f7fa')
        row1.pack(pady=8)
        row2 = tk.Frame(cards_container, bg='#f5f7fa')
        row2.pack(pady=8)
        row3 = tk.Frame(cards_container, bg='#f5f7fa')
        row3.pack(pady=8)
        
        # Buttons based on role
        if self.current_role == 'admin':
            
            # Admin Panel button
            admin_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            admin_card.pack(side='left', padx=10)
            tk.Label(admin_card, text="⚙️", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            admin_btn = tk.Button(admin_card, text="Admin Panel", 
                              font=('Segoe UI', 11, 'bold'),
                              bg='#6c5ce7', fg='white',
                              width=22, height=2,
                              relief='flat', cursor='hand2',
                              activebackground='#5f4fd1',
                              command=self.show_admin_panel)
            admin_btn.pack(padx=15, pady=(5, 15))
            
            # Add Student button
            add_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            add_card.pack(side='left', padx=10)
            tk.Label(add_card, text="➕", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            add_btn = tk.Button(add_card, text="Add Student", 
                              font=('Segoe UI', 11, 'bold'),
                              bg='#1e3a5f', fg='white',
                              width=22, height=2,
                              relief='flat', cursor='hand2',
                              activebackground='#2c5282',
                              command=self.show_add_student)
            add_btn.pack(padx=15, pady=(5, 15))
            
            # Start Recognition button
            recog_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            recog_card.pack(side='left', padx=10)
            tk.Label(recog_card, text="📷", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            check_btn = tk.Button(recog_card, text="Start Recognition", 
                                font=('Segoe UI', 11, 'bold'),
                                bg='#00b894', fg='white',
                                width=22, height=2,
                                relief='flat', cursor='hand2',
                                activebackground='#00a383',
                                command=self.show_camera_selection)
            check_btn.pack(padx=15, pady=(5, 15))
            
            # View Reports button
            report_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            report_card.pack(side='left', padx=10)
            tk.Label(report_card, text="📊", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            reports_btn = tk.Button(report_card, text="View Reports", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='#0984e3', fg='white',
                                  width=22, height=2,
                                  relief='flat', cursor='hand2',
                                  activebackground='#0770c9',
                                  command=self.show_reports)
            reports_btn.pack(padx=15, pady=(5, 15))
        
        elif self.current_role in ['hod', 'dy_hod']:
            # View Reports button
            report_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            report_card.pack(side='left', padx=10)
            tk.Label(report_card, text="📊", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            reports_btn = tk.Button(report_card, text="View Reports", 
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='#0984e3', fg='white',
                                  width=22, height=2,
                                  relief='flat', cursor='hand2',
                                  activebackground='#0770c9',
                                  command=self.show_reports)
            reports_btn.pack(padx=15, pady=(5, 15))
            
            # View Unauthorized Access button
            unauth_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0, highlightbackground='#e0e0e0', highlightthickness=1)
            unauth_card.pack(side='left', padx=10)
            tk.Label(unauth_card, text="⚠️", font=('Segoe UI', 30), bg='#ffffff').pack(pady=(15, 5))
            unauthorized_btn = tk.Button(unauth_card, text="Unauthorized Logs", 
                                        font=('Segoe UI', 11, 'bold'),
                                        bg='#d63031', fg='white',
                                        width=22, height=2,
                                        relief='flat', cursor='hand2',
                                        activebackground='#c72929',
                                        command=self.show_unauthorized_logs)
            unauthorized_btn.pack(padx=15, pady=(5, 15))
        
        # Bottom buttons
        bottom_frame = tk.Frame(row3, bg='#f5f7fa')
        bottom_frame.pack()
        
        # Logout button
        logout_btn = tk.Button(bottom_frame, text="Logout", 
                             font=('Segoe UI', 10),
                             bg='#b2bec3', fg='#2d3436',
                             width=15, height=1,
                             relief='flat', cursor='hand2',
                             activebackground='#a1acb3',
                             command=self.logout)
        logout_btn.pack(side='left', padx=8, pady=10)
        
        # Quit button
        quit_btn = tk.Button(bottom_frame, text="Quit Application", 
                           font=('Segoe UI', 10),
                           bg='#636e72', fg='white',
                           width=15, height=1,
                           relief='flat', cursor='hand2',
                           activebackground='#555d61',
                           command=self.quit_application)
        quit_btn.pack(side='left', padx=8, pady=10)
    
    def show_admin_panel(self):
        """Show admin panel interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20, fill='x')
        
        title_label = tk.Label(title_frame, text="Admin Panel", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(content_frame)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Sections Tab
        sections_frame = tk.Frame(notebook, bg='white')
        notebook.add(sections_frame, text='Manage Sections')
        self.create_sections_tab(sections_frame)
        
        # Time Slots Tab
        timeslots_frame = tk.Frame(notebook, bg='white')
        notebook.add(timeslots_frame, text='Manage Time Slots')
        self.create_timeslots_tab(timeslots_frame)
        
        # Cameras Tab
        cameras_frame = tk.Frame(notebook, bg='white')
        notebook.add(cameras_frame, text='Manage Cameras')
        self.create_cameras_tab(cameras_frame)
        
        # Users Tab
        users_frame = tk.Frame(notebook, bg='white')
        notebook.add(users_frame, text='Manage Users')
        self.create_users_tab(users_frame)
        
        # Back button
        back_btn = tk.Button(content_frame, text="Back to Home", 
                           font=('Arial', 11, 'bold'),
                           bg='#95a5a6', fg='white',
                           width=15, height=2,
                           command=self.create_main_interface)
        back_btn.pack(pady=10)
    
    def create_sections_tab(self, parent):
        """Create sections management tab"""
        # Add section frame
        add_frame = tk.LabelFrame(parent, text="Add New Section", 
                                 font=('Arial', 12, 'bold'),
                                 bg='white', padx=10, pady=10)
        add_frame.pack(pady=10, padx=10, fill='x')
        
        # Section name
        tk.Label(add_frame, text="Section Name (e.g., 8CS-B):", 
                font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        section_name_entry = tk.Entry(add_frame, font=('Arial', 10), width=15)
        section_name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Department
        tk.Label(add_frame, text="Department:", 
                font=('Arial', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5)
        dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(add_frame, textvariable=dept_var, 
                                 values=list(self.config['departments'].keys()),
                                 state='readonly', width=10)
        dept_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Semester
        tk.Label(add_frame, text="Semester:", 
                font=('Arial', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5)
        semester_var = tk.StringVar()
        semester_combo = ttk.Combobox(add_frame, textvariable=semester_var, 
                                     values=[str(i) for i in range(1, 9)],
                                     state='readonly', width=5)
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
                self.cursor.execute("""
                    INSERT INTO sections (name, department_code, semester)
                    VALUES (?, ?, ?)
                """, (name, dept, int(sem)))
                self.conn.commit()
                section_name_entry.delete(0, tk.END)
                refresh_sections_list()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"Section {name} already exists!")
        
        tk.Button(add_frame, text="Add Section", 
                 font=('Arial', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 command=add_section).grid(row=0, column=6, pady=5, padx=10)
        
        # List frame
        list_frame = tk.LabelFrame(parent, text="Existing Sections", 
                                  font=('Arial', 12, 'bold'),
                                  bg='white', padx=10, pady=10)
        list_frame.pack(pady=10, padx=10, fill='both', expand=True)
        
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
            
            self.cursor.execute("""
                SELECT s.id, s.name, s.department_code, s.semester, s.camera_id
                FROM sections s
                ORDER BY s.name
            """)
            
            for row in self.cursor.fetchall():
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
                    self.cursor.execute("DELETE FROM sections WHERE id = ?", (section_id,))
                    self.conn.commit()
                    refresh_sections_list()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        tk.Button(list_frame, text="Delete Selected", 
                 font=('Arial', 10),
                 bg='#e74c3c', fg='white',
                 command=delete_section).pack(pady=5)
    
    def create_timeslots_tab(self, parent):
        """Create time slots management tab"""
        # Add time slot frame
        add_frame = tk.LabelFrame(parent, text="Add Time Slot", 
                                 font=('Arial', 12, 'bold'),
                                 bg='white', padx=10, pady=10)
        add_frame.pack(pady=10, padx=10, fill='x')
        
        # Get sections for dropdown
        self.cursor.execute("SELECT id, name FROM sections ORDER BY name")
        sections = self.cursor.fetchall()
        section_dict = {f"{s[1]}": s[0] for s in sections}
        
        # Section
        tk.Label(add_frame, text="Section:", 
                font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        section_var = tk.StringVar()
        section_combo = ttk.Combobox(add_frame, textvariable=section_var, 
                                    values=list(section_dict.keys()),
                                    state='readonly', width=12)
        section_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Day
        tk.Label(add_frame, text="Day:", 
                font=('Arial', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5)
        day_var = tk.StringVar()
        day_combo = ttk.Combobox(add_frame, textvariable=day_var, 
                               values=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
                               state='readonly', width=10)
        day_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Start time
        tk.Label(add_frame, text="Start (HH:MM):", 
                font=('Arial', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5)
        start_entry = tk.Entry(add_frame, font=('Arial', 10), width=8)
        start_entry.grid(row=0, column=5, pady=5, padx=5)
        
        # End time
        tk.Label(add_frame, text="End (HH:MM):", 
                font=('Arial', 10), bg='white').grid(row=1, column=0, sticky='w', pady=5)
        end_entry = tk.Entry(add_frame, font=('Arial', 10), width=8)
        end_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Subject
        tk.Label(add_frame, text="Subject:", 
                font=('Arial', 10), bg='white').grid(row=1, column=2, sticky='w', pady=5)
        subject_entry = tk.Entry(add_frame, font=('Arial', 10), width=15)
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
                self.cursor.execute("""
                    INSERT INTO time_slots (section_id, day_of_week, start_time, end_time, subject)
                    VALUES (?, ?, ?, ?, ?)
                """, (section_id, day, start, end, subject))
                self.conn.commit()
                start_entry.delete(0, tk.END)
                end_entry.delete(0, tk.END)
                subject_entry.delete(0, tk.END)
                refresh_timeslots_list()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(add_frame, text="Add Time Slot", 
                 font=('Arial', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 command=add_timeslot).grid(row=1, column=4, pady=5, padx=10, columnspan=2)
        
        # List frame
        list_frame = tk.LabelFrame(parent, text="Existing Time Slots", 
                                  font=('Arial', 12, 'bold'),
                                  bg='white', padx=10, pady=10)
        list_frame.pack(pady=10, padx=10, fill='both', expand=True)
        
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
            
            self.cursor.execute("""
                SELECT t.id, s.name, t.day_of_week, t.start_time, t.end_time, t.subject
                FROM time_slots t
                JOIN sections s ON t.section_id = s.id
                ORDER BY s.name, t.day_of_week, t.start_time
            """)
            
            for row in self.cursor.fetchall():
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
                    self.cursor.execute("DELETE FROM time_slots WHERE id = ?", (slot_id,))
                    self.conn.commit()
                    refresh_timeslots_list()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        tk.Button(list_frame, text="Delete Selected", 
                 font=('Arial', 10),
                 bg='#e74c3c', fg='white',
                 command=delete_timeslot).pack(pady=5)
    
    def create_cameras_tab(self, parent):
        """Create cameras management tab"""
        # Add camera frame
        add_frame = tk.LabelFrame(parent, text="Add/Configure Camera", 
                                 font=('Arial', 12, 'bold'),
                                 bg='white', padx=10, pady=10)
        add_frame.pack(pady=10, padx=10, fill='x')
        
        # Get sections
        self.cursor.execute("SELECT id, name FROM sections ORDER BY name")
        sections = self.cursor.fetchall()
        section_dict = {f"{s[1]}": s[0] for s in sections}
        
        # Camera index
        tk.Label(add_frame, text="Camera Index:", 
                font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        camera_idx_var = tk.StringVar()
        camera_idx_combo = ttk.Combobox(add_frame, textvariable=camera_idx_var, 
                                       values=['0', '1'],
                                       state='readonly', width=5)
        camera_idx_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Section
        tk.Label(add_frame, text="Assigned Section:", 
                font=('Arial', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5)
        cam_section_var = tk.StringVar()
        cam_section_combo = ttk.Combobox(add_frame, textvariable=cam_section_var, 
                                        values=list(section_dict.keys()),
                                        state='readonly', width=12)
        cam_section_combo.grid(row=0, column=3, pady=5, padx=5)
        
        # Location
        tk.Label(add_frame, text="Location:", 
                font=('Arial', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5)
        location_entry = tk.Entry(add_frame, font=('Arial', 10), width=15)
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
                self.cursor.execute("""
                    INSERT INTO cameras (camera_index, section_id, location, status)
                    VALUES (?, ?, ?, 'active')
                """, (int(cam_idx), section_id, location))
                
                # Update section with camera_id
                camera_id = self.cursor.lastrowid
                self.cursor.execute("UPDATE sections SET camera_id = ? WHERE id = ?", 
                                  (camera_id, section_id))
                
                self.conn.commit()
                location_entry.delete(0, tk.END)
                refresh_cameras_list()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(add_frame, text="Add Camera", 
                 font=('Arial', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 command=add_camera).grid(row=0, column=6, pady=5, padx=10)
        
        # List frame
        list_frame = tk.LabelFrame(parent, text="Configured Cameras", 
                                  font=('Arial', 12, 'bold'),
                                  bg='white', padx=10, pady=10)
        list_frame.pack(pady=10, padx=10, fill='both', expand=True)
        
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
            
            self.cursor.execute("""
                SELECT c.id, c.camera_index, s.name, c.location, c.status
                FROM cameras c
                LEFT JOIN sections s ON c.section_id = s.id
                ORDER BY c.camera_index
            """)
            
            for row in self.cursor.fetchall():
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
                    self.cursor.execute("DELETE FROM cameras WHERE id = ?", (cam_id,))
                    self.conn.commit()
                    refresh_cameras_list()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        tk.Button(list_frame, text="Delete Selected", 
                 font=('Arial', 10),
                 bg='#e74c3c', fg='white',
                 command=delete_camera).pack(pady=5)
    
    def create_users_tab(self, parent):
        """Create users management tab"""
        # Add user frame
        add_frame = tk.LabelFrame(parent, text="Add New User", 
                                 font=('Arial', 12, 'bold'),
                                 bg='white', padx=10, pady=10)
        add_frame.pack(pady=10, padx=10, fill='x')
        
        # Username
        tk.Label(add_frame, text="Username:", 
                font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        username_entry = tk.Entry(add_frame, font=('Arial', 10), width=12)
        username_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Password
        tk.Label(add_frame, text="Password:", 
                font=('Arial', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5)
        user_password_entry = tk.Entry(add_frame, font=('Arial', 10), width=12, show='*')
        user_password_entry.grid(row=0, column=3, pady=5, padx=5)
        
        # Email
        tk.Label(add_frame, text="Email:", 
                font=('Arial', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5)
        email_entry = tk.Entry(add_frame, font=('Arial', 10), width=20)
        email_entry.grid(row=0, column=5, pady=5, padx=5)
        
        # Role
        tk.Label(add_frame, text="Role:", 
                font=('Arial', 10), bg='white').grid(row=1, column=0, sticky='w', pady=5)
        role_var = tk.StringVar()
        role_combo = ttk.Combobox(add_frame, textvariable=role_var, 
                                 values=['admin', 'hod', 'dy_hod'],
                                 state='readonly', width=10)
        role_combo.grid(row=1, column=1, pady=5, padx=5)
        
        # Department
        tk.Label(add_frame, text="Department:", 
                font=('Arial', 10), bg='white').grid(row=1, column=2, sticky='w', pady=5)
        user_dept_var = tk.StringVar()
        user_dept_combo = ttk.Combobox(add_frame, textvariable=user_dept_var, 
                                      values=['ALL'] + list(self.config['departments'].keys()),
                                      state='readonly', width=10)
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
                password_hash = self.hash_password(password)
                self.cursor.execute("""
                    INSERT INTO users (username, password, email, role, department)
                    VALUES (?, ?, ?, ?, ?)
                """, (username, password_hash, email, role, dept))
                self.conn.commit()
                username_entry.delete(0, tk.END)
                user_password_entry.delete(0, tk.END)
                email_entry.delete(0, tk.END)
                refresh_users_list()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", f"Username {username} already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add: {str(e)}")
        
        tk.Button(add_frame, text="Add User", 
                 font=('Arial', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 command=add_user).grid(row=1, column=4, pady=5, padx=10, columnspan=2)
        
        # List frame
        list_frame = tk.LabelFrame(parent, text="Existing Users", 
                                  font=('Arial', 12, 'bold'),
                                  bg='white', padx=10, pady=10)
        list_frame.pack(pady=10, padx=10, fill='both', expand=True)
        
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
            
            self.cursor.execute("""
                SELECT id, username, email, role, department
                FROM users
                ORDER BY role, username
            """)
            
            for row in self.cursor.fetchall():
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
            
            if username == self.current_user['username']:
                messagebox.showerror("Error", "Cannot delete your own account!")
                return
            
            if messagebox.askyesno("Confirm", f"Delete user {username}?"):
                try:
                    self.cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
                    self.conn.commit()
                    refresh_users_list()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        tk.Button(list_frame, text="Delete Selected", 
                 font=('Arial', 10),
                 bg='#e74c3c', fg='white',
                 command=delete_user).pack(pady=5)
    
    def show_add_student(self):
        """Show enhanced add student interface with registration number and section"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20)
        
        title_label = tk.Label(title_frame, text="Add a Student", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text="Enter student details and capture face data", 
                                font=('Arial', 12), 
                                fg='white', bg='#2c3e50')
        subtitle_label.pack(pady=(5, 0))
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Form frame
        form_frame = tk.Frame(content_frame, bg='#ecf0f1')
        form_frame.pack(pady=40)
        
        # Name
        tk.Label(form_frame, text="Student Name:", 
                font=('Arial', 12, 'bold'), 
                bg='#ecf0f1', fg='#34495e').grid(row=0, column=0, sticky='w', pady=10, padx=10)
        self.student_name_entry = tk.Entry(form_frame, font=('Arial', 12), width=25, relief='solid', bd=1)
        self.student_name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Registration Number
        tk.Label(form_frame, text="Registration No:", 
                font=('Arial', 12, 'bold'), 
                bg='#ecf0f1', fg='#34495e').grid(row=1, column=0, sticky='w', pady=10, padx=10)
        self.reg_no_entry = tk.Entry(form_frame, font=('Arial', 12), width=25, relief='solid', bd=1)
        self.reg_no_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Example label
        tk.Label(form_frame, text="(e.g., PIET22cs063)", 
                font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').grid(row=1, column=2, sticky='w', pady=10)
        
        # Section
        tk.Label(form_frame, text="Section:", 
                font=('Arial', 12, 'bold'), 
                bg='#ecf0f1', fg='#34495e').grid(row=2, column=0, sticky='w', pady=10, padx=10)
        
        # Get sections from database
        self.cursor.execute("SELECT id, name FROM sections ORDER BY name")
        sections = self.cursor.fetchall()
        self.section_dict = {f"{s[1]}": s[0] for s in sections}
        
        self.student_section_var = tk.StringVar()
        section_combo = ttk.Combobox(form_frame, textvariable=self.student_section_var,
                                    values=list(self.section_dict.keys()),
                                    state='readonly',
                                    font=('Arial', 12), width=23)
        section_combo.grid(row=2, column=1, pady=10, padx=10)
        
        if not sections:
            tk.Label(form_frame, text="⚠ No sections found! Add sections first.", 
                    font=('Arial', 10, 'bold'), 
                    bg='#ecf0f1', fg='#e74c3c').grid(row=3, column=0, columnspan=3, pady=10)
        
        # Button frame
        btn_frame = tk.Frame(content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=40)
        
        # Cancel button
        cancel_btn = tk.Button(btn_frame, text="Cancel", 
                             font=('Arial', 12),
                             bg='#bdc3c7', fg='#2c3e50',
                             width=10, height=2,
                             command=self.create_main_interface)
        cancel_btn.pack(side='left', padx=20)
        
        # Next button
        next_btn = tk.Button(btn_frame, text="Next", 
                           font=('Arial', 12, 'bold'),
                           bg='#34495e', fg='white',
                           width=10, height=2,
                           command=self.proceed_to_capture_enhanced)
        next_btn.pack(side='right', padx=20)
    
    def proceed_to_capture_enhanced(self):
        """Proceed to capture with validation"""
        name = self.student_name_entry.get().strip()
        reg_no = self.reg_no_entry.get().strip().upper()
        section = self.student_section_var.get()
        
        if not all([name, reg_no, section]):
            messagebox.showerror("Error", "Please fill all fields!")
            return
        
        # Validate registration number format
        if not self.validate_registration_no(reg_no):
            messagebox.showerror("Error", "Invalid registration number format!\nFormat: PIET22cs063")
            return
        
        # Check if registration number already exists
        self.cursor.execute("SELECT id FROM students WHERE registration_no = ?", (reg_no,))
        if self.cursor.fetchone():
            messagebox.showerror("Error", f"Registration number {reg_no} already exists!")
            return
        
        self.current_student = name
        self.current_reg_no = reg_no
        self.current_section_id = self.section_dict[section]
        self.captured_images = 0
        self.show_capture_interface()
    
    def validate_registration_no(self, reg_no):
        """Validate registration number format"""
        # Format: PIET22cs063
        if len(reg_no) < 10:
            return False
        
        # Should start with college name
        college = self.config['system']['college_name']
        if not reg_no.startswith(college.upper()):
            return False
        
        return True
    
    def show_capture_interface(self):
        """Show capture data and train classifier interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20)
        
        title_label = tk.Label(title_frame, text="Capture Face Data", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, 
                                text=f"Student: {self.current_student} | Reg: {self.current_reg_no}", 
                                font=('Arial', 12), 
                                fg='white', bg='#2c3e50')
        subtitle_label.pack(pady=(5, 0))
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # App title
        app_title = tk.Label(content_frame, text="🎓 Student Identifier", 
                           font=('Arial', 18, 'bold'), 
                           bg='#ecf0f1', fg='#2c3e50')
        app_title.pack(pady=20)
        
        # Counter
        self.counter_label = tk.Label(content_frame, 
                                    text=f"Number of images captured = {self.captured_images}", 
                                    font=('Arial', 14, 'bold'), 
                                    bg='#ecf0f1', fg='#34495e')
        self.counter_label.pack(pady=20)
        
        # Button frame
        btn_frame = tk.Frame(content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=40)
        
        # Capture button
        self.capture_btn = tk.Button(btn_frame, text="Capture Data Set", 
                                   font=('Arial', 12, 'bold'),
                                   bg='#34495e', fg='white',
                                   width=15, height=2,
                                   command=self.start_capture)
        self.capture_btn.pack(side='left', padx=20)
        
        # Train button
        self.train_btn = tk.Button(btn_frame, text="Train The Model", 
                                 font=('Arial', 12, 'bold'),
                                 bg='#27ae60', fg='white',
                                 width=15, height=2,
                                 command=self.train_model_enhanced,
                                 state='disabled')
        self.train_btn.pack(side='right', padx=20)
    
    def start_capture(self):
        """Start capturing face data"""
        self.capture_btn.config(state='disabled', text='Capturing...')
        
        def capture_thread():
            try:
                # Create directory for student images
                student_dir = f"student_images/{self.current_reg_no}"
                os.makedirs(student_dir, exist_ok=True)
                
                cap = cv2.VideoCapture(0)  # Using laptop camera (index 0)
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                
                count = 0
                target_images = 30
                
                while count < target_images:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                    
                    for (x, y, w, h) in faces:
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                        face_img = gray[y:y+h, x:x+w]
                        
                        # Save face image
                        img_path = f"{student_dir}/face_{count}.jpg"
                        cv2.imwrite(img_path, face_img)
                        count += 1
                        
                        # Update counter
                        self.root.after(0, self.update_counter, count)
                        
                        cv2.putText(frame, f'Captured: {count}/{target_images}', (10, 30), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        
                        if count >= target_images:
                            break
                    
                    cv2.imshow(f'Capturing {self.current_student} - Press ESC to stop', frame)
                    
                    if cv2.waitKey(1) & 0xFF == 27 or count >= target_images:
                        break
                
                cap.release()
                cv2.destroyAllWindows()
                
                # Enable train button
                self.root.after(0, lambda: self.train_btn.config(state='normal'))
                self.root.after(0, lambda: self.capture_btn.config(state='normal', text='Capture Data Set'))
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Capture failed: {str(e)}"))
                self.root.after(0, lambda: self.capture_btn.config(state='normal', text='Capture Data Set'))
        
        threading.Thread(target=capture_thread, daemon=True).start()
    
    def update_counter(self, count):
        """Update image counter"""
        self.captured_images = count
        self.counter_label.config(text=f"Number of images captured = {self.captured_images}")
    
    def train_model_enhanced(self):
        """Train model and save to database with registration number"""
        try:
            student_dir = f"student_images/{self.current_reg_no}"
            if not os.path.exists(student_dir):
                messagebox.showerror("Error", "No images found for training!")
                return
            
            face_samples = []
            labels = []
            image_files = [f for f in os.listdir(student_dir) if f.endswith('.jpg')]
            
            if len(image_files) == 0:
                messagebox.showerror("Error", "No valid images found!")
                return
            
            # Prepare training data
            for img_file in image_files:
                img_path = os.path.join(student_dir, img_file)
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                
                if img is not None:
                    img = cv2.resize(img, (100, 100))
                    face_samples.append(img)
                    labels.append(1)
            
            if not face_samples:
                messagebox.showerror("Error", "No valid face samples found!")
                return
            
            # Train recognizer
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            recognizer.train(face_samples, np.array(labels))
            
            # Save model
            model_path = f"models/{self.current_reg_no}_model.yml"
            os.makedirs("models", exist_ok=True)
            recognizer.save(model_path)
            
            # Save to database
            model_path_blob = model_path.encode('utf-8')
            
            self.cursor.execute("""
                INSERT INTO students (name, registration_no, section_id, face_encoding)
                VALUES (?, ?, ?, ?)
            """, (self.current_student, self.current_reg_no, self.current_section_id, model_path_blob))
            
            self.conn.commit()
            self.create_main_interface()
        
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"Registration number {self.current_reg_no} already exists!")
        except Exception as e:
            messagebox.showerror("Error", f"Training failed: {str(e)}")
    
    def show_camera_selection(self):
        """Show camera selection for recognition"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20)
        
        title_label = tk.Label(title_frame, text="Select Camera/Section", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Get cameras
        self.cursor.execute("""
            SELECT c.id, c.camera_index, s.name, c.location, s.id
            FROM cameras c
            JOIN sections s ON c.section_id = s.id
            WHERE c.status = 'active'
            ORDER BY c.camera_index
        """)
        cameras = self.cursor.fetchall()
        
        if not cameras:
            tk.Label(content_frame, text="No cameras configured!", 
                    font=('Arial', 16, 'bold'), 
                    bg='#ecf0f1', fg='#e74c3c').pack(pady=50)
            
            tk.Button(content_frame, text="Back", 
                     font=('Arial', 12),
                     bg='#95a5a6', fg='white',
                     width=10, height=2,
                     command=self.create_main_interface).pack(pady=20)
            return
        
        # Camera selection
        tk.Label(content_frame, text="Select Camera:", 
                font=('Arial', 14, 'bold'), 
                bg='#ecf0f1', fg='#34495e').pack(pady=20)
        
        self.camera_var = tk.StringVar()
        self.camera_dict = {}
        
        for cam in cameras:
            cam_id, cam_idx, section_name, location, section_id = cam
            label = f"Camera {cam_idx} - {section_name} ({location})"
            self.camera_dict[label] = {'cam_id': cam_id, 'cam_idx': cam_idx, 
                                       'section_id': section_id, 'section_name': section_name}
        
        camera_combo = ttk.Combobox(content_frame, textvariable=self.camera_var,
                                   values=list(self.camera_dict.keys()),
                                   state='readonly',
                                   font=('Arial', 12), width=40)
        camera_combo.pack(pady=10)
        
        # Buttons
        btn_frame = tk.Frame(content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=40)
        
        tk.Button(btn_frame, text="Cancel", 
                 font=('Arial', 12),
                 bg='#bdc3c7', fg='#2c3e50',
                 width=15, height=2,
                 command=self.create_main_interface).pack(side='left', padx=20)
        
        tk.Button(btn_frame, text="Start Recognition", 
                 font=('Arial', 12, 'bold'),
                 bg='#27ae60', fg='white',
                 width=15, height=2,
                 command=self.start_recognition_enhanced).pack(side='right', padx=20)
    
    def start_recognition_enhanced(self):
        """Start recognition with section verification"""
        camera_label = self.camera_var.get()
        if not camera_label:
            messagebox.showerror("Error", "Please select a camera!")
            return
        
        camera_info = self.camera_dict[camera_label]
        
        def recognition_thread():
            try:
                # Load all students with their sections
                self.cursor.execute("""
                    SELECT s.id, s.name, s.registration_no, s.section_id, s.face_encoding, sec.name
                    FROM students s
                    JOIN sections sec ON s.section_id = sec.id
                """)
                students_data = self.cursor.fetchall()
                
                if not students_data:
                    self.root.after(0, lambda: messagebox.showerror("Error", "No trained students found!"))
                    return
                
                # Load recognizers
                recognizers = {}
                student_info = {}
                
                for student_id, name, reg_no, section_id, model_path_blob, section_name in students_data:
                    try:
                        model_path = model_path_blob.decode('utf-8')
                        if os.path.exists(model_path):
                            recognizer = cv2.face.LBPHFaceRecognizer_create()
                            recognizer.read(model_path)
                            recognizers[reg_no] = recognizer
                            student_info[reg_no] = {
                                'id': student_id,
                                'name': name,
                                'section_id': section_id,
                                'section_name': section_name
                            }
                    except Exception as e:
                        print(f"Error loading model for {reg_no}: {e}")
                        continue
                
                if not recognizers:
                    self.root.after(0, lambda: messagebox.showerror("Error", "No valid models found!"))
                    return
                
                cap = cv2.VideoCapture(camera_info['cam_idx'])
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                
                expected_section_id = camera_info['section_id']
                expected_section_name = camera_info['section_name']
                
                last_attendance = {}  # Track last attendance time
                cooldown = self.config['system']['attendance_cooldown_minutes']
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                    
                    for (x, y, w, h) in faces:
                        face_img = gray[y:y+h, x:x+w]
                        face_img = cv2.resize(face_img, (100, 100))
                        
                        best_reg_no = None
                        best_confidence = 0
                        
                        # Test against all models
                        for reg_no, recognizer in recognizers.items():
                            try:
                                label, confidence = recognizer.predict(face_img)
                                confidence_percentage = max(0, (100 - confidence) / 100)
                                
                                if confidence_percentage > self.config['system']['recognition_tolerance'] and confidence_percentage > best_confidence:
                                    best_confidence = confidence_percentage
                                    best_reg_no = reg_no
                            except:
                                continue
                        
                        if best_reg_no and best_reg_no in student_info:
                            student = student_info[best_reg_no]
                            is_authorized = (student['section_id'] == expected_section_id)
                            
                            # Check if in valid time slot
                            in_time_slot = self.check_time_slot(expected_section_id)
                            
                            if is_authorized and in_time_slot:
                                # Mark attendance with cooldown
                                current_time = datetime.now()
                                if best_reg_no not in last_attendance or \
                                   (current_time - last_attendance[best_reg_no]).total_seconds() > cooldown * 60:
                                    self.record_attendance_enhanced(student['id'], expected_section_id, camera_info['cam_id'])
                                    last_attendance[best_reg_no] = current_time
                                
                                # Green box for authorized
                                color = (0, 255, 0)
                                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                                cv2.rectangle(frame, (x, y-30), (x+w, y), color, cv2.FILLED)
                                text = f"{student['name']} - {student['section_name']}"
                                cv2.putText(frame, text, (x+5, y-10), 
                                          cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
                            else:
                                # Red box for unauthorized
                                color = (0, 0, 255)
                                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 3)
                                cv2.rectangle(frame, (x, y-30), (x+w, y), color, cv2.FILLED)
                                
                                if not is_authorized:
                                    text = f"UNAUTHORIZED: {student['name']}"
                                    # Log and send email
                                    self.handle_unauthorized_access(frame[y:y+h, x:x+w], student, 
                                                                   expected_section_name, camera_info)
                                else:
                                    text = "Outside Time Slot"
                                
                                cv2.putText(frame, text, (x+5, y-10), 
                                          cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
                        else:
                            # Unknown face
                            color = (128, 128, 128)
                            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                            cv2.putText(frame, "Unknown", (x+5, y-10), 
                                      cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
                    
                    # Display info
                    info_text = f"Section: {expected_section_name} | Camera: {camera_info['cam_idx']}"
                    cv2.putText(frame, info_text, (10, frame.shape[0] - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                    cv2.imshow('Student Recognition - Press ESC to exit', frame)
                    
                    if cv2.waitKey(1) & 0xFF == 27:
                        break
                
                cap.release()
                cv2.destroyAllWindows()
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Recognition failed: {str(e)}"))
        
        threading.Thread(target=recognition_thread, daemon=True).start()
    
    def check_time_slot(self, section_id):
        """Check if current time is within any time slot for the section"""
        current_day = datetime.now().strftime('%A')
        current_time = datetime.now().time()
        
        self.cursor.execute("""
            SELECT start_time, end_time FROM time_slots
            WHERE section_id = ? AND day_of_week = ?
        """, (section_id, current_day))
        
        slots = self.cursor.fetchall()
        
        for start_str, end_str in slots:
            try:
                start_time = datetime.strptime(start_str, '%H:%M').time()
                end_time = datetime.strptime(end_str, '%H:%M').time()
                
                if start_time <= current_time <= end_time:
                    return True
            except:
                continue
        
        return False
    
    def record_attendance_enhanced(self, student_id, section_id, camera_id):
        """Record attendance with section and camera info"""
        try:
            self.cursor.execute("""
                INSERT INTO attendance (student_id, section_id, camera_id, status)
                VALUES (?, ?, ?, 'present')
            """, (student_id, section_id, camera_id))
            
            self.cursor.execute("""
                UPDATE students SET last_seen = CURRENT_TIMESTAMP WHERE id = ?
            """, (student_id,))
            
            self.conn.commit()
            print(f"Attendance recorded for student ID: {student_id}")
        except Exception as e:
            print(f"Error recording attendance: {e}")
    
    def handle_unauthorized_access(self, face_image, student, expected_section, camera_info):
        """Handle unauthorized student access"""
        try:
            # Save screenshot
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            screenshot_path = f"{self.config['system']['unauthorized_screenshot_folder']}/{student['name']}_{timestamp}.jpg"
            cv2.imwrite(screenshot_path, face_image)
            
            # Log to database
            self.cursor.execute("""
                INSERT INTO unauthorized_access 
                (student_id, registration_no, expected_section, actual_section, screenshot_path)
                SELECT id, registration_no, ?, ?, ?
                FROM students WHERE id = ?
            """, (expected_section, student['section_name'], screenshot_path, student['id']))
            
            unauthorized_id = self.cursor.lastrowid
            self.conn.commit()
            
            # Send email to HOD in background
            threading.Thread(target=self.send_unauthorized_email, 
                           args=(student, expected_section, screenshot_path, camera_info),
                           daemon=True).start()
            
        except Exception as e:
            print(f"Error handling unauthorized access: {e}")
    
    def send_unauthorized_email(self, student, expected_section, screenshot_path, camera_info):
        """Send email alert to HOD"""
        try:
            # Get department code from section
            self.cursor.execute("""
                SELECT department_code FROM sections WHERE name = ?
            """, (expected_section,))
            result = self.cursor.fetchone()
            
            if not result:
                return
            
            dept_code = result[0]
            dept_info = self.config['departments'].get(dept_code)
            
            if not dept_info:
                return
            
            # Email configuration
            sender_email = self.config['email']['sender_email']
            sender_password = self.config['email']['sender_password']
            hod_email = dept_info['hod_email']
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = hod_email
            msg['Subject'] = self.config['email']['alert_subject'].format(section=expected_section)
            
            # Email body
            body = f"""
Dear HOD,

This is an automated alert from the Student Identification System.

UNAUTHORIZED ACCESS DETECTED:

Student Name: {student['name']}
Registration No: {student.get('reg_no', 'N/A')}
Student's Section: {student['section_name']}
Detected in Section: {expected_section}
Camera Location: {camera_info['location']}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Please find the attached screenshot of the student.

This requires your immediate attention.

Regards,
Student Identification System
{self.config['system']['college_name']}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach screenshot
            if os.path.exists(screenshot_path):
                with open(screenshot_path, 'rb') as f:
                    img = MIMEImage(f.read())
                    img.add_header('Content-Disposition', 'attachment', 
                                 filename=os.path.basename(screenshot_path))
                    msg.attach(img)
            
            # Send email
            with smtplib.SMTP(self.config['email']['smtp_server'], 
                            self.config['email']['smtp_port']) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            # Update email sent status
            self.cursor.execute("""
                UPDATE unauthorized_access 
                SET email_sent = 1 
                WHERE student_id = ? AND screenshot_path = ?
            """, (student['id'], screenshot_path))
            self.conn.commit()
            
            print(f"Email sent to HOD for unauthorized access by {student['name']}")
        
        except Exception as e:
            print(f"Error sending email: {e}")
    
    def show_reports(self):
        """Show reports interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20, fill='x')
        
        title_label = tk.Label(title_frame, text="Reports & Analytics", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        # Main content
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Create notebook for different reports
        notebook = ttk.Notebook(content_frame)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Attendance Report Tab
        attendance_frame = tk.Frame(notebook, bg='white')
        notebook.add(attendance_frame, text='Attendance Report')
        self.create_attendance_report(attendance_frame)
        
        # Students List Tab
        students_frame = tk.Frame(notebook, bg='white')
        notebook.add(students_frame, text='Students List')
        self.create_students_list(students_frame)
        
        # Back button
        tk.Button(content_frame, text="Back to Home", 
                 font=('Arial', 11, 'bold'),
                 bg='#95a5a6', fg='white',
                 width=15, height=2,
                 command=self.create_main_interface).pack(pady=10)
    
    def create_attendance_report(self, parent):
        """Create attendance report view"""
        # Filter frame
        filter_frame = tk.Frame(parent, bg='white', pady=10)
        filter_frame.pack(fill='x', padx=10)
        
        tk.Label(filter_frame, text="Date:", font=('Arial', 10), bg='white').pack(side='left', padx=5)
        date_entry = tk.Entry(filter_frame, font=('Arial', 10), width=12)
        date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        date_entry.pack(side='left', padx=5)
        
        def load_attendance():
            for item in tree.get_children():
                tree.delete(item)
            
            date = date_entry.get()
            
            self.cursor.execute("""
                SELECT s.name, s.registration_no, sec.name, a.timestamp, a.status
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                JOIN sections sec ON a.section_id = sec.id
                WHERE DATE(a.timestamp) = ?
                ORDER BY a.timestamp DESC
            """, (date,))
            
            for row in self.cursor.fetchall():
                tree.insert('', 'end', values=row)
        
        tk.Button(filter_frame, text="Load", font=('Arial', 10), 
                 bg='#3498db', fg='white',
                 command=load_attendance).pack(side='left', padx=5)
        
        # Treeview
        columns = ('Name', 'Reg No', 'Section', 'Time', 'Status')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        load_attendance()
    
    def create_students_list(self, parent):
        """Create students list view"""
        # Treeview
        columns = ('ID', 'Name', 'Reg No', 'Section', 'Created', 'Last Seen')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load students
        self.cursor.execute("""
            SELECT s.id, s.name, s.registration_no, sec.name, s.created_at, s.last_seen
            FROM students s
            JOIN sections sec ON s.section_id = sec.id
            ORDER BY s.name
        """)
        
        for row in self.cursor.fetchall():
            tree.insert('', 'end', values=row)
    
    def show_unauthorized_logs(self):
        """Show unauthorized access logs"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20, fill='x')
        
        title_label = tk.Label(title_frame, text="Unauthorized Access Logs", 
                             font=('Arial', 24, 'bold'), 
                             fg='white', bg='#2c3e50')
        title_label.pack()
        
        # Main content
        content_frame = tk.Frame(self.root, bg='#ecf0f1', relief='raised', bd=2)
        content_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Treeview
        columns = ('Date/Time', 'Student', 'Reg No', 'Student Section', 'Detected In', 'Email Sent')
        tree = ttk.Treeview(content_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Date/Time':
                tree.column(col, width=150)
            else:
                tree.column(col, width=120)
        
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(content_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load unauthorized access logs
        self.cursor.execute("""
            SELECT ua.timestamp, s.name, ua.registration_no, ua.actual_section, 
                   ua.expected_section, ua.email_sent
            FROM unauthorized_access ua
            LEFT JOIN students s ON ua.student_id = s.id
            ORDER BY ua.timestamp DESC
            LIMIT 100
        """)
        
        for row in self.cursor.fetchall():
            email_status = "✓ Yes" if row[5] else "✗ No"
            tree.insert('', 'end', values=(*row[:5], email_status))
        
        # Back button
        tk.Button(content_frame, text="Back to Home", 
                 font=('Arial', 11, 'bold'),
                 bg='#95a5a6', fg='white',
                 width=15, height=2,
                 command=self.create_main_interface).pack(pady=10)
    
    def logout(self):
        """Logout and return to login screen"""
        self.current_user = None
        self.current_role = None
        self.show_login_screen()
    
    def quit_application(self):
        """Quit the application"""
        if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
            self.conn.close()
            self.root.quit()
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentIdentificationSystem(root)
    root.protocol("WM_DELETE_WINDOW", app.quit_application)
    root.mainloop()
