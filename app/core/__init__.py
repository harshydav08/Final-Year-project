"""Core package for Student Identification System"""

from .authentication import AuthenticationManager
from .face_recognition import FaceRecognitionManager
from .email_handler import EmailHandler

__all__ = ['AuthenticationManager', 'FaceRecognitionManager', 'EmailHandler']
