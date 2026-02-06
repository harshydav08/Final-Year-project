"""
Validators Module
Contains validation functions for various inputs
"""

import re


class Validators:
    """Input validation functions"""
    
    @staticmethod
    def validate_registration_no(reg_no, college_name="PIET"):
        """
        Validate registration number format
        Format: PIET22cs063
        Args:
            reg_no: Registration number to validate
            college_name: College name prefix (default: PIET)
        Returns: True if valid, False otherwise
        """
        if not reg_no or len(reg_no) < 10:
            return False
        
        # Should start with college name
        if not reg_no.upper().startswith(college_name.upper()):
            return False
        
        # Basic pattern check: PIET + 2 digits (year) + 2-3 letters (course) + 3 digits (roll)
        pattern = rf"^{college_name.upper()}\d{{2}}[A-Z]{{2,3}}\d{{3}}$"
        return bool(re.match(pattern, reg_no.upper()))
    
    @staticmethod
    def validate_section_name(section_name):
        """
        Validate section name format
        Format: 8CS-B (semester-course-section)
        Returns: True if valid, False otherwise
        """
        if not section_name:
            return False
        
        # Pattern: 1-8 (semester) + 2-3 letters (course) + - + letter (section)
        pattern = r"^[1-8][A-Z]{2,3}-[A-Z]$"
        return bool(re.match(pattern, section_name.upper()))
    
    @staticmethod
    def validate_email(email):
        """
        Validate email format
        Returns: True if valid, False otherwise
        """
        if not email:
            return False
        
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_time_format(time_str):
        """
        Validate time format (HH:MM)
        Returns: True if valid, False otherwise
        """
        if not time_str:
            return False
        
        pattern = r"^([0-1][0-9]|2[0-3]):[0-5][0-9]$"
        return bool(re.match(pattern, time_str))
    
    @staticmethod
    def validate_username(username):
        """
        Validate username format
        - 3-20 characters
        - Only alphanumeric and underscore
        Returns: True if valid, False otherwise
        """
        if not username or len(username) < 3 or len(username) > 20:
            return False
        
        pattern = r"^[a-zA-Z0-9_]+$"
        return bool(re.match(pattern, username))
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        - Minimum 6 characters
        Returns: (is_valid, message)
        """
        if not password:
            return False, "Password cannot be empty"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        return True, "Password is valid"
