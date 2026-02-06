"""
Main Application Module
Central application controller integrating all components
"""

import tkinter as tk
from tkinter import messagebox
import os

from .config import ConfigManager
from .database import DatabaseManager
from .core import AuthenticationManager, FaceRecognitionManager, EmailHandler
from .gui import (LoginScreen, Dashboard, AdminPanel, StudentManagement, 
                  CameraRecognition, Reports, UnauthorizedLogs)
from .utils import Validators


class StudentIdentificationApp:
    """Main application class"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎓 Advanced Student Identification System")
        self.root.geometry("1100x780")
        self.root.configure(bg='#1e3a5f')
        self.root.resizable(False, False)
        
        # Initialize configuration
        try:
            self.config = ConfigManager()
        except FileNotFoundError as e:
            messagebox.showerror("Error", str(e))
            self.root.quit()
            return
        
        # Create required directories
        os.makedirs(self.config.system['unauthorized_screenshot_folder'], exist_ok=True)
        os.makedirs('models', exist_ok=True)
        os.makedirs('student_images', exist_ok=True)
        
        # Initialize core components
        self.db = DatabaseManager()
        self.db.init_database(self.config.config)
        
        self.auth = AuthenticationManager(self.db)
        self.face_rec = FaceRecognitionManager(self.config.config)
        self.email_handler = EmailHandler(self.config.config)
        
        # Initialize GUI components
        self.login_screen = LoginScreen(self.root, self.auth, self.show_dashboard)
        self.dashboard = Dashboard(
            self.root, self.auth, self.db,
            on_admin_panel=self.show_admin_panel,
            on_add_student=self.show_add_student,
            on_recognition=self.show_camera_selection,
            on_reports=self.show_reports,
            on_unauthorized_logs=self.show_unauthorized_logs,
            on_logout=self.logout,
            on_quit=self.quit_application,
            on_student_management=self.show_student_list
        )
        self.admin_panel = AdminPanel(self.root, self.db, self.auth, self.config.config, self.show_dashboard)
        self.student_mgmt = StudentManagement(self.root, self.db, self.face_rec, Validators, 
                                             self.config.config, self.show_dashboard)
        self.camera_recog = CameraRecognition(self.root, self.db, self.face_rec, self.email_handler,
                                              self.config.config, self.show_dashboard)
        self.reports = Reports(self.root, self.db, self.auth, self.config.config, self.show_dashboard)
        self.unauthorized_logs = UnauthorizedLogs(self.root, self.db, self.auth, 
                                                  self.config.config, self.show_dashboard)
        
        # Show login screen
        self.login_screen.show()
    
    def show_dashboard(self):
        """Show main dashboard"""
        self.dashboard.show()
    
    def show_admin_panel(self):
        """Show admin panel for managing system"""
        self.admin_panel.show()
    
    def show_add_student(self):
        """Show add student interface"""
        self.student_mgmt.show_add_student()
    
    def show_student_list(self):
        """Show student list/management interface"""
        self.student_mgmt.show_student_list()
    
    def show_camera_selection(self):
        """Show camera selection for recognition"""
        self.camera_recog.show_camera_selection()
    
    def show_reports(self):
        """Show reports interface"""
        self.reports.show()
    
    def show_unauthorized_logs(self):
        """Show unauthorized access logs"""
        self.unauthorized_logs.show()
    
    def logout(self):
        """Logout current user"""
        if messagebox.askyesno("Confirm", "Are you sure you want to logout?"):
            self.auth.logout()
            self.login_screen.show()
    
    def quit_application(self):
        """Quit the application"""
        if messagebox.askyesno("Confirm", "Are you sure you want to quit?"):
            self.db.close()
            self.root.quit()


def run():
    """Run the application"""
    root = tk.Tk()
    app = StudentIdentificationApp(root)
    root.mainloop()
