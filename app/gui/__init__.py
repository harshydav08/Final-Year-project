"""GUI package for Student Identification System"""

from .login_screen import LoginScreen
from .dashboard import Dashboard
from .admin_panel import AdminPanel
from .student_management import StudentManagement
from .camera_recognition import CameraRecognition
from .reports import Reports
from .unauthorized_logs import UnauthorizedLogs

__all__ = ['LoginScreen', 'Dashboard', 'AdminPanel', 'StudentManagement', 
           'CameraRecognition', 'Reports', 'UnauthorizedLogs']
