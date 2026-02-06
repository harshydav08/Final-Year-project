"""
Login Screen Module
Handles the login interface
"""

import tkinter as tk
from tkinter import messagebox


class LoginScreen:
    """Login screen interface"""
    
    def __init__(self, root, auth_manager, on_success):
        self.root = root
        self.auth_manager = auth_manager
        self.on_success = on_success
        self.username_entry = None
        self.password_entry = None
    
    def show(self):
        """Display login screen"""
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
                            command=self._handle_login)
        login_btn.pack(pady=25)
        
        # Bind Enter key to login
        self.password_entry.bind('<Return>', lambda e: self._handle_login())
        
        # Info label
        info_label = tk.Label(login_frame, 
                            text="Default: admin / admin123", 
                            font=('Segoe UI', 9), 
                            bg='#ffffff', fg='#95a5a6')
        info_label.pack(pady=8)
        
        # Focus on username
        self.username_entry.focus()
    
    def _handle_login(self):
        """Handle login button click"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return
        
        user = self.auth_manager.authenticate(username, password)
        
        if user:
            self.on_success()
        else:
            messagebox.showerror("Error", "Invalid username or password!")
