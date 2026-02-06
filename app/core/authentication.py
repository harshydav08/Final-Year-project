"""
Authentication Module
Handles user authentication and password management
"""

import hashlib


class AuthenticationManager:
    """Manages user authentication"""
    
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None
        self.current_role = None
    
    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username, password):
        """
        Authenticate user with username and password
        Returns: dict with user info if successful, None otherwise
        """
        if not username or not password:
            return None
        
        password_hash = self.hash_password(password)
        user_data = self.db.authenticate_user(username, password_hash)
        
        if user_data:
            self.current_user = {
                'id': user_data[0],
                'username': user_data[1],
                'role': user_data[2],
                'department': user_data[3]
            }
            self.current_role = user_data[2]
            return self.current_user
        
        return None
    
    def logout(self):
        """Logout current user"""
        self.current_user = None
        self.current_role = None
    
    def is_authenticated(self):
        """Check if user is authenticated"""
        return self.current_user is not None
    
    def has_role(self, role):
        """Check if current user has specific role"""
        return self.current_role == role
    
    def is_admin(self):
        """Check if current user is admin"""
        return self.has_role('admin')
    
    def get_current_user(self):
        """Get current user info"""
        return self.current_user
    
    def get_current_role(self):
        """Get current user role"""
        return self.current_role
