"""App package - Student Identification System"""

__version__ = '2.0.0'
__author__ = 'Final Year Project Team'

from .database import DatabaseManager
from .core import AuthenticationManager, FaceRecognitionManager, EmailHandler
from .gui import LoginScreen, Dashboard
from .utils import Validators

__all__ = [
    'DatabaseManager',
    'AuthenticationManager',
    'FaceRecognitionManager',
    'EmailHandler',
    'LoginScreen',
    'Dashboard',
    'Validators'
]
