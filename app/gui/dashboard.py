"""
Dashboard Module
Main dashboard interface with role-based menu cards
"""

import tkinter as tk
from datetime import datetime
import threading


class Dashboard:
    """Main dashboard interface"""
    
    def __init__(self, root, auth_manager, db_manager, on_admin_panel, on_add_student, 
                 on_recognition, on_reports, on_unauthorized_logs, on_logout, on_quit,
                 on_student_management=None):
        self.root = root
        self.auth_manager = auth_manager
        self.db = db_manager
        self.on_admin_panel = on_admin_panel
        self.on_add_student = on_add_student
        self.on_recognition = on_recognition
        self.on_reports = on_reports
        self.on_unauthorized_logs = on_unauthorized_logs
        self.on_logout = on_logout
        self.on_quit = on_quit
        self.on_student_management = on_student_management
        self.auto_refresh_enabled = True
        self.stats_labels = {}
    
    def show(self):
        """Display dashboard"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        current_user = self.auth_manager.get_current_user()
        current_role = self.auth_manager.get_current_role()
        
        # Title with user info
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        # Top bar
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        title_label = tk.Label(top_bar, text="Dashboard", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        user_info_label = tk.Label(top_bar, 
                                  text=f"{current_user['username']} • {current_role.upper()}", 
                                  font=('Segoe UI', 10), 
                                  fg='#b8d4f1', bg='#1e3a5f')
        user_info_label.pack(side='right')
        
        # Main content
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Statistics Cards Section
        stats_section = tk.Frame(content_frame, bg='#f5f7fa')
        stats_section.pack(pady=10, padx=30, fill='x')
        
        self._create_statistics_cards(stats_section)
        
        # Welcome section
        welcome_frame = tk.Frame(content_frame, bg='#f5f7fa')
        welcome_frame.pack(pady=10)
        
        app_title = tk.Label(welcome_frame, text="Quick Actions", 
                           font=('Segoe UI', 16, 'bold'), 
                           bg='#f5f7fa', fg='#2c3e50')
        app_title.pack(pady=(0, 5))
        
        # Cards container
        cards_container = tk.Frame(content_frame, bg='#f5f7fa')
        cards_container.pack(pady=5)
        
        # Create grid rows
        row1 = tk.Frame(cards_container, bg='#f5f7fa')
        row1.pack(pady=5)
        row2 = tk.Frame(cards_container, bg='#f5f7fa')
        row2.pack(pady=5)
        row3 = tk.Frame(cards_container, bg='#f5f7fa')
        row3.pack(pady=5)
        
        # Role-based menu
        if current_role == 'admin':
            self._create_admin_menu(row1, row2, row3)
        elif current_role == 'hod':
            self._create_hod_full_menu(row1, row2, row3)
        elif current_role == 'dy_hod':
            self._create_hod_menu(row1, row2, row3)
        
        # Bottom buttons
        bottom_frame = tk.Frame(row3, bg='#f5f7fa')
        bottom_frame.pack()
        
        logout_btn = tk.Button(bottom_frame, text="Logout", 
                             font=('Segoe UI', 10),
                             bg='#b2bec3', fg='#2d3436',
                             width=15, height=1,
                             relief='flat', cursor='hand2',
                             activebackground='#a1acb3',
                             command=self.on_logout)
        logout_btn.pack(side='left', padx=8, pady=10)
        
        quit_btn = tk.Button(bottom_frame, text="Quit Application", 
                           font=('Segoe UI', 10),
                           bg='#636e72', fg='white',
                           width=15, height=1,
                           relief='flat', cursor='hand2',
                           activebackground='#555d61',
                           command=self.on_quit)
        quit_btn.pack(side='left', padx=8, pady=10)
        
        # Start auto-refresh
        self._start_auto_refresh()
    
    def _create_statistics_cards(self, parent):
        """Create statistics cards showing key metrics"""
        # Fetch statistics
        stats = self._get_dashboard_stats()
        
        # Card container
        cards_row = tk.Frame(parent, bg='#f5f7fa')
        cards_row.pack(fill='x')
        
        # Card data: (title, value, icon, color)
        card_data = [
            ("Total Students", stats['total_students'], "👥", "#3498db"),
            ("Active Sections", stats['active_sections'], "📚", "#9b59b6"),
            ("Today's Attendance", f"{stats['today_attendance_percent']}%", "✅", "#2ecc71"),
            ("Cameras Active", f"{stats['active_cameras']}/{stats['total_cameras']}", "📹", "#e74c3c"),
        ]
        
        for title, value, icon, color in card_data:
            self._create_stat_card(cards_row, title, value, icon, color)
    
    def _create_stat_card(self, parent, title, value, icon, color):
        """Create a single stat card"""
        card = tk.Frame(parent, bg='white', relief='flat', bd=0,
                       highlightbackground='#e0e0e0', highlightthickness=1)
        card.pack(side='left', padx=8, pady=5, ipadx=12, ipady=8)
        
        # Icon
        icon_label = tk.Label(card, text=icon, font=('Segoe UI', 20), bg='white')
        icon_label.pack(pady=(3, 0))
        
        # Value
        value_label = tk.Label(card, text=str(value), 
                              font=('Segoe UI', 18, 'bold'), 
                              bg='white', fg=color)
        value_label.pack()
        
        # Title
        title_label = tk.Label(card, text=title, 
                              font=('Segoe UI', 9), 
                              bg='white', fg='#7f8c8d')
        title_label.pack(pady=(0, 3))
        
        # Store reference for updates
        self.stats_labels[title] = value_label
    
    def _get_dashboard_stats(self):
        """Fetch dashboard statistics"""
        try:
            # Total students
            total_students = self.db.conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            
            # Active sections
            active_sections = self.db.conn.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
            
            # Today's attendance
            today = datetime.now().strftime('%Y-%m-%d')
            today_attendance = self.db.conn.execute(
                "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE DATE(timestamp) = ?", 
                (today,)
            ).fetchone()[0]
            
            attendance_percent = round((today_attendance / total_students * 100) if total_students > 0 else 0, 1)
            
            # Cameras
            cameras = self.db.conn.execute("SELECT COUNT(*) FROM cameras").fetchall()
            total_cameras = cameras[0][0] if cameras else 0
            active_cameras = total_cameras  # Assume all are active for now
            
            return {
                'total_students': total_students,
                'active_sections': active_sections,
                'today_attendance_percent': attendance_percent,
                'active_cameras': active_cameras,
                'total_cameras': total_cameras
            }
        except Exception as e:
            print(f"Error fetching stats: {e}")
            return {
                'total_students': 0,
                'active_sections': 0,
                'today_attendance_percent': 0,
                'active_cameras': 0,
                'total_cameras': 0
            }
    
    def _start_auto_refresh(self):
        """Start auto-refresh of statistics"""
        def refresh():
            if self.auto_refresh_enabled:
                self._update_statistics()
                # Schedule next refresh in 10 seconds
                self.root.after(10000, refresh)
        
        # Start after 10 seconds
        self.root.after(10000, refresh)
    
    def _update_statistics(self):
        """Update statistics cards with latest data"""
        try:
            # Check if widgets still exist before updating
            if not self.stats_labels:
                return
            
            stats = self._get_dashboard_stats()
            
            # Update each stat label only if it still exists
            if "Total Students" in self.stats_labels:
                try:
                    if self.stats_labels["Total Students"].winfo_exists():
                        self.stats_labels["Total Students"].config(text=str(stats['total_students']))
                except:
                    pass
            
            if "Active Sections" in self.stats_labels:
                try:
                    if self.stats_labels["Active Sections"].winfo_exists():
                        self.stats_labels["Active Sections"].config(text=str(stats['active_sections']))
                except:
                    pass
            
            if "Today's Attendance" in self.stats_labels:
                try:
                    if self.stats_labels["Today's Attendance"].winfo_exists():
                        self.stats_labels["Today's Attendance"].config(text=f"{stats['today_attendance_percent']}%")
                except:
                    pass
            
            if "Cameras Active" in self.stats_labels:
                try:
                    if self.stats_labels["Cameras Active"].winfo_exists():
                        self.stats_labels["Cameras Active"].config(
                            text=f"{stats['active_cameras']}/{stats['total_cameras']}"
                        )
                except:
                    pass
        except Exception as e:
            # Silently fail if widgets are destroyed
            pass
    
    def _create_admin_menu(self, row1, row2, row3):
        """Create admin menu cards"""
        # Admin Panel
        admin_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0, 
                             highlightbackground='#e0e0e0', highlightthickness=1)
        admin_card.pack(side='left', padx=8)
        tk.Label(admin_card, text="⚙️", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(admin_card, text="Admin Panel", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#6c5ce7', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#5f4fd1',
                  command=self.on_admin_panel).pack(padx=12, pady=(3, 10))
        
        # Add Student
        add_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                           highlightbackground='#e0e0e0', highlightthickness=1)
        add_card.pack(side='left', padx=8)
        tk.Label(add_card, text="➕", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(add_card, text="Add Student", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#1e3a5f', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#2c5282',
                  command=self.on_add_student).pack(padx=12, pady=(3, 10))
        
        # Recognition
        recog_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                             highlightbackground='#e0e0e0', highlightthickness=1)
        recog_card.pack(side='left', padx=8)
        tk.Label(recog_card, text="📷", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(recog_card, text="Start Recognition", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#00b894', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#00a383',
                  command=self.on_recognition).pack(padx=12, pady=(3, 10))
        
        # Reports
        report_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                              highlightbackground='#e0e0e0', highlightthickness=1)
        report_card.pack(side='left', padx=8)
        tk.Label(report_card, text="📊", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(report_card, text="View Reports", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#0984e3', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#0770c9',
                  command=self.on_reports).pack(padx=12, pady=(3, 10))
    
    def _create_hod_full_menu(self, row1, row2, row3):
        """Create full HOD menu cards with add student capability"""
        # Student Management
        student_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                               highlightbackground='#e0e0e0', highlightthickness=1)
        student_card.pack(side='left', padx=8)
        tk.Label(student_card, text="👥", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        student_btn = tk.Button(student_card, text="Student Management", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#1e3a5f', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#2c5282',
                  command=self.on_student_management)
        student_btn.pack(padx=12, pady=(3, 10))
        if not self.on_student_management:
            student_btn.config(state='disabled')
        
        # Add Student
        add_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                           highlightbackground='#e0e0e0', highlightthickness=1)
        add_card.pack(side='left', padx=8)
        tk.Label(add_card, text="➕", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(add_card, text="Add Student", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#6c5ce7', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#5f4fd1',
                  command=self.on_add_student).pack(padx=12, pady=(3, 10))
        
        # Start Recognition
        recog_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                             highlightbackground='#e0e0e0', highlightthickness=1)
        recog_card.pack(side='left', padx=8)
        tk.Label(recog_card, text="📷", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(recog_card, text="Start Recognition", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#00b894', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#00a383',
                  command=self.on_recognition).pack(padx=12, pady=(3, 10))
        
        # Reports
        report_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                              highlightbackground='#e0e0e0', highlightthickness=1)
        report_card.pack(side='left', padx=8)
        tk.Label(report_card, text="📊", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(report_card, text="View Reports", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#0984e3', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#0770c9',
                  command=self.on_reports).pack(padx=12, pady=(3, 10))
        
        # Unauthorized Logs
        unauth_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                              highlightbackground='#e0e0e0', highlightthickness=1)
        unauth_card.pack(side='left', padx=8)
        tk.Label(unauth_card, text="⚠️", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(unauth_card, text="Unauthorized Logs", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#d63031', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#c72929',
                  command=self.on_unauthorized_logs).pack(padx=12, pady=(3, 10))
    
    def _create_hod_menu(self, row1, row2, row3):
        """Create HOD/Dy HOD menu cards"""
        # Student Management
        student_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                               highlightbackground='#e0e0e0', highlightthickness=1)
        student_card.pack(side='left', padx=8)
        tk.Label(student_card, text="👥", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        student_btn = tk.Button(student_card, text="Student Management", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#1e3a5f', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#2c5282',
                  command=self.on_student_management)
        student_btn.pack(padx=12, pady=(3, 10))
        if not self.on_student_management:
            student_btn.config(state='disabled')
        
        # Start Recognition
        recog_card = tk.Frame(row1, bg='#ffffff', relief='flat', bd=0,
                             highlightbackground='#e0e0e0', highlightthickness=1)
        recog_card.pack(side='left', padx=8)
        tk.Label(recog_card, text="📷", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(recog_card, text="Start Recognition", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#00b894', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#00a383',
                  command=self.on_recognition).pack(padx=12, pady=(3, 10))
        
        # Reports
        report_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                              highlightbackground='#e0e0e0', highlightthickness=1)
        report_card.pack(side='left', padx=8)
        tk.Label(report_card, text="📊", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(report_card, text="View Reports", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#0984e3', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#0770c9',
                  command=self.on_reports).pack(padx=12, pady=(3, 10))
        
        # Unauthorized Logs
        unauth_card = tk.Frame(row2, bg='#ffffff', relief='flat', bd=0,
                              highlightbackground='#e0e0e0', highlightthickness=1)
        unauth_card.pack(side='left', padx=8)
        tk.Label(unauth_card, text="⚠️", font=('Segoe UI', 24), bg='#ffffff').pack(pady=(10, 3))
        tk.Button(unauth_card, text="Unauthorized Logs", 
                  font=('Segoe UI', 10, 'bold'),
                  bg='#d63031', fg='white',
                  width=18, height=1,
                  relief='flat', cursor='hand2',
                  activebackground='#c72929',
                  command=self.on_unauthorized_logs).pack(padx=12, pady=(3, 10))
