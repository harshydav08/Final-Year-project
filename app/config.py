"""
Configuration Module
Loads and manages application configuration
"""

import json
import os


class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, config_path='config.json'):
        self.config_path = config_path
        self.config = self.load()
    
    def load(self):
        """Load configuration from JSON file"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"{self.config_path} not found!")
        
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def get(self, *keys):
        """Get configuration value by nested keys"""
        value = self.config
        for key in keys:
            value = value.get(key, {})
        return value
    
    def save(self):
        """Save configuration to JSON file"""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    @property
    def email(self):
        """Get email configuration"""
        return self.config.get('email', {})
    
    @property
    def system(self):
        """Get system configuration"""
        return self.config.get('system', {})
    
    @property
    def departments(self):
        """Get departments configuration"""
        return self.config.get('departments', {})
    
    @property
    def default_admin(self):
        """Get default admin configuration"""
        return self.config.get('default_admin', {})
