"""
Unauthorized Access Logs Module
Display and manage unauthorized access attempts
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os


class UnauthorizedLogs:
    """View unauthorized access logs"""
    
    def __init__(self, root, db_manager, auth_manager, config, on_back):
        self.root = root
        self.db = db_manager
        self.auth = auth_manager
        self.config = config
        self.on_back = on_back
    
    def show(self):
        """Display unauthorized logs interface"""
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
        
        title_label = tk.Label(top_bar, text="🚨 Unauthorized Access Logs", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        user = self.auth.get_current_user()
        user_info = tk.Label(top_bar, 
                            text=f"{user['username']} • {user['role'].upper()}", 
                            font=('Segoe UI', 10), 
                            fg='#b8d4f1', bg='#1e3a5f')
        user_info.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Filter frame
        filter_frame = tk.Frame(content_frame, bg='#ffffff', relief='flat', bd=0,
                               highlightbackground='#e0e0e0', highlightthickness=1)
        filter_frame.pack(pady=20, padx=20, fill='x')
        
        filter_inner = tk.Frame(filter_frame, bg='#ffffff')
        filter_inner.pack(pady=15, padx=15)
        
        tk.Label(filter_inner, text="Show:", 
                font=('Segoe UI', 10, 'bold'), 
                bg='#ffffff').pack(side='left', padx=(0, 10))
        
        # Refresh button
        refresh_btn = tk.Button(filter_inner, text="🔄 Refresh", 
                              font=('Segoe UI', 10, 'bold'),
                              bg='#1e3a5f', fg='white',
                              relief='flat', cursor='hand2',
                              padx=20, pady=8,
                              command=lambda: self._load_logs(results_frame))
        refresh_btn.pack(side='left', padx=5)
        
        # Clear all button (admin only)
        if self.auth.is_admin():
            clear_btn = tk.Button(filter_inner, text="🗑️ Clear All Logs", 
                                font=('Segoe UI', 10, 'bold'),
                                bg='#d63031', fg='white',
                                relief='flat', cursor='hand2',
                                padx=20, pady=8,
                                command=lambda: self._clear_logs(results_frame))
            clear_btn.pack(side='left', padx=5)
        
        # Results frame
        results_frame = tk.Frame(content_frame, bg='#f5f7fa')
        results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Initial load
        self._load_logs(results_frame)
    
    def _load_logs(self, parent):
        """Load and display unauthorized access logs"""
        # Clear previous content
        for widget in parent.winfo_children():
            widget.destroy()
        
        # Get logs from database
        logs = self.db.get_unauthorized_logs()
        
        if not logs:
            # No logs card
            no_logs_card = tk.Frame(parent, bg='#ffffff', relief='flat', bd=0,
                                   highlightbackground='#e0e0e0', highlightthickness=1)
            no_logs_card.pack(pady=50, padx=100)
            
            tk.Label(no_logs_card, text="✅", 
                    font=('Segoe UI', 60), 
                    bg='#ffffff').pack(pady=(30, 10))
            
            tk.Label(no_logs_card, text="No Unauthorized Access", 
                    font=('Segoe UI', 18, 'bold'), 
                    bg='#ffffff', fg='#00b894').pack(pady=10)
            
            tk.Label(no_logs_card, text="All students have been detected in their authorized sections", 
                    font=('Segoe UI', 10), 
                    bg='#ffffff', fg='#7f8c8d').pack(pady=(5, 30))
            return
        
        # Create treeview with card
        table_card = tk.Frame(parent, bg='#ffffff', relief='flat', bd=0,
                             highlightbackground='#e0e0e0', highlightthickness=1)
        table_card.pack(fill='both', expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_card, orient="vertical")
        hsb = ttk.Scrollbar(table_card, orient="horizontal")
        
        columns = ('ID', 'Student', 'Reg No', 'Expected', 'Detected In', 'Timestamp', 'Email', 'Screenshot')
        tree = ttk.Treeview(table_card, columns=columns, show='headings',
                           yscrollcommand=vsb.set, xscrollcommand=hsb.set,
                           height=15)
        
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)
        
        # Configure columns
        tree.heading('ID', text='ID')
        tree.heading('Student', text='Student Name')
        tree.heading('Reg No', text='Registration No')
        tree.heading('Expected', text='Expected Section')
        tree.heading('Detected In', text='Detected In')
        tree.heading('Timestamp', text='Timestamp')
        tree.heading('Email', text='Email Sent')
        tree.heading('Screenshot', text='Screenshot')
        
        tree.column('ID', width=50, anchor='center')
        tree.column('Student', width=150, anchor='w')
        tree.column('Reg No', width=120, anchor='center')
        tree.column('Expected', width=100, anchor='center')
        tree.column('Detected In', width=100, anchor='center')
        tree.column('Timestamp', width=150, anchor='center')
        tree.column('Email', width=80, anchor='center')
        tree.column('Screenshot', width=100, anchor='center')
        
        # Insert data
        for log in logs:
            log_id, student_id, reg_no, expected, actual, timestamp, screenshot, email_sent = log
            
            # Get student name
            student_name = self.db.get_student_name_by_id(student_id) if student_id else 'Unknown'
            
            email_status = '✅ Yes' if email_sent else '❌ No'
            screenshot_status = '📷 Yes' if screenshot and os.path.exists(screenshot) else '❌ No'
            
            tree.insert('', 'end', values=(
                log_id,
                student_name,
                reg_no or 'N/A',
                expected or 'N/A',
                actual or 'N/A',
                timestamp,
                email_status,
                screenshot_status
            ), tags=('warning',))
        
        # Style for warning rows
        tree.tag_configure('warning', background='#fff5f5')
        
        # Double-click to view screenshot
        def on_double_click(event):
            item = tree.selection()[0]
            values = tree.item(item, 'values')
            log_id = values[0]
            
            # Get full log details
            log_details = self.db.get_unauthorized_log_by_id(log_id)
            if log_details and log_details[6]:  # screenshot_path
                screenshot_path = log_details[6]
                if os.path.exists(screenshot_path):
                    os.startfile(screenshot_path)  # Open screenshot
                else:
                    messagebox.showerror("Error", "Screenshot file not found!")
            else:
                messagebox.showinfo("Info", "No screenshot available for this log")
        
        tree.bind('<Double-Button-1>', on_double_click)
        
        # Pack elements
        vsb.pack(side='right', fill='y')
        hsb.pack(side='bottom', fill='x')
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Summary
        summary_frame = tk.Frame(parent, bg='#fff3cd', relief='solid', bd=1)
        summary_frame.pack(fill='x', pady=(10, 0))
        
        summary_text = f"⚠️ Total Unauthorized Access Attempts: {len(logs)}"
        if len(logs) > 0:
            summary_text += " • Double-click any row to view screenshot"
        
        tk.Label(summary_frame, text=summary_text, 
                font=('Segoe UI', 10, 'bold'),
                bg='#fff3cd', fg='#856404').pack(pady=10)
    
    def _clear_logs(self, parent):
        """Clear all unauthorized logs (admin only)"""
        if not self.auth.is_admin():
            messagebox.showerror("Error", "Only administrators can clear logs!")
            return
        
        confirm = messagebox.askyesno(
            "Confirm Clear All",
            "Are you sure you want to delete ALL unauthorized access logs?\n\n"
            "This action cannot be undone!",
            icon='warning'
        )
        
        if confirm:
            self.db.clear_unauthorized_logs()
            messagebox.showinfo("Success", "All unauthorized logs have been cleared")
            self._load_logs(parent)
