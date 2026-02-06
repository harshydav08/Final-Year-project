"""
Database Manager
Handles all database operations for the Student Identification System
"""

import sqlite3
import hashlib
from datetime import datetime


class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self, db_path='students.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        """Connect to the database"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
    
    def init_database(self, config):
        """Initialize database with all required tables"""
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL,
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Departments table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                hod_email TEXT,
                dy_hod_email TEXT
            )
        ''')
        
        # Sections table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                department_code TEXT NOT NULL,
                semester INTEGER NOT NULL,
                camera_id INTEGER,
                FOREIGN KEY (department_code) REFERENCES departments (code)
            )
        ''')
        
        # Time slots table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS time_slots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section_id INTEGER NOT NULL,
                day_of_week TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                subject TEXT,
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Students table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                registration_no TEXT UNIQUE NOT NULL,
                section_id INTEGER NOT NULL,
                face_encoding BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP,
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                section_id INTEGER,
                camera_id INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'present',
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        # Unauthorized access table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS unauthorized_access (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                registration_no TEXT,
                expected_section TEXT,
                actual_section TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                screenshot_path TEXT,
                email_sent BOOLEAN DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES students (id)
            )
        ''')
        
        # Cameras table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cameras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                camera_index INTEGER NOT NULL,
                section_id INTEGER,
                location TEXT,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (section_id) REFERENCES sections (id)
            )
        ''')
        
        self.conn.commit()
        self._init_default_data(config)
    
    def _init_default_data(self, config):
        """Initialize default admin and departments"""
        try:
            # Check if admin exists
            self.cursor.execute("SELECT id FROM users WHERE username = ?", 
                              (config['default_admin']['username'],))
            if not self.cursor.fetchone():
                admin_password = hashlib.sha256(config['default_admin']['password'].encode()).hexdigest()
                self.cursor.execute("""
                    INSERT INTO users (username, password, email, role, department) 
                    VALUES (?, ?, ?, 'admin', 'ALL')
                """, (config['default_admin']['username'], 
                      admin_password, 
                      config['default_admin']['email']))
            
            # Initialize departments
            for dept_code, dept_info in config['departments'].items():
                self.cursor.execute("SELECT id FROM departments WHERE code = ?", (dept_code,))
                if not self.cursor.fetchone():
                    self.cursor.execute("""
                        INSERT INTO departments (code, name, hod_email, dy_hod_email)
                        VALUES (?, ?, ?, ?)
                    """, (dept_code, dept_info['name'], dept_info['hod_email'], dept_info['dy_hod_email']))
            
            self.conn.commit()
        except Exception as e:
            print(f"Error initializing default data: {e}")
    
    # User operations
    def authenticate_user(self, username, password_hash):
        """Authenticate user credentials"""
        self.cursor.execute("""
            SELECT id, username, role, department FROM users 
            WHERE username = ? AND password = ?
        """, (username, password_hash))
        return self.cursor.fetchone()
    
    def add_user(self, username, password_hash, email, role, department):
        """Add a new user"""
        self.cursor.execute("""
            INSERT INTO users (username, password, email, role, department)
            VALUES (?, ?, ?, ?, ?)
        """, (username, password_hash, email, role, department))
        self.conn.commit()
    
    def get_all_users(self):
        """Get all users"""
        self.cursor.execute("""
            SELECT id, username, email, role, department
            FROM users
            ORDER BY role, username
        """)
        return self.cursor.fetchall()
    
    def delete_user(self, user_id):
        """Delete a user"""
        self.cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()
    
    # Section operations
    def add_section(self, name, department_code, semester):
        """Add a new section"""
        self.cursor.execute("""
            INSERT INTO sections (name, department_code, semester)
            VALUES (?, ?, ?)
        """, (name, department_code, semester))
        self.conn.commit()
    
    def get_all_sections(self):
        """Get all sections"""
        self.cursor.execute("""
            SELECT s.id, s.name, s.department_code, s.semester, s.camera_id
            FROM sections s
            ORDER BY s.name
        """)
        return self.cursor.fetchall()
    
    def get_sections(self):
        """Get all sections (alias for get_all_sections)"""
        return self.get_all_sections()
    
    def get_sections_dict(self):
        """Get sections as name:id dictionary"""
        self.cursor.execute("SELECT id, name FROM sections ORDER BY name")
        sections = self.cursor.fetchall()
        return {s[1]: s[0] for s in sections}
    
    def delete_section(self, section_id):
        """Delete a section"""
        self.cursor.execute("DELETE FROM sections WHERE id = ?", (section_id,))
        self.conn.commit()
    
    # Time slot operations
    def add_time_slot(self, section_id, day, start_time, end_time, subject):
        """Add a time slot"""
        self.cursor.execute("""
            INSERT INTO time_slots (section_id, day_of_week, start_time, end_time, subject)
            VALUES (?, ?, ?, ?, ?)
        """, (section_id, day, start_time, end_time, subject))
        self.conn.commit()
    
    def get_all_time_slots(self):
        """Get all time slots"""
        self.cursor.execute("""
            SELECT t.id, s.name, t.day_of_week, t.start_time, t.end_time, t.subject
            FROM time_slots t
            JOIN sections s ON t.section_id = s.id
            ORDER BY s.name, t.day_of_week, t.start_time
        """)
        return self.cursor.fetchall()
    
    def delete_time_slot(self, slot_id):
        """Delete a time slot"""
        self.cursor.execute("DELETE FROM time_slots WHERE id = ?", (slot_id,))
        self.conn.commit()
    
    def check_time_slot(self, section_id):
        """Check if current time is within any time slot"""
        current_day = datetime.now().strftime('%A')
        current_time = datetime.now().time()
        
        self.cursor.execute("""
            SELECT start_time, end_time FROM time_slots
            WHERE section_id = ? AND day_of_week = ?
        """, (section_id, current_day))
        
        slots = self.cursor.fetchall()
        for start_str, end_str in slots:
            try:
                start_time = datetime.strptime(start_str, '%H:%M').time()
                end_time = datetime.strptime(end_str, '%H:%M').time()
                if start_time <= current_time <= end_time:
                    return True
            except:
                continue
        return False
    
    # Camera operations
    def add_camera(self, camera_index, section_id, location):
        """Add a camera"""
        self.cursor.execute("""
            INSERT INTO cameras (camera_index, section_id, location, status)
            VALUES (?, ?, ?, 'active')
        """, (camera_index, section_id, location))
        camera_id = self.cursor.lastrowid
        self.cursor.execute("UPDATE sections SET camera_id = ? WHERE id = ?", 
                          (camera_id, section_id))
        self.conn.commit()
    
    def get_all_cameras(self):
        """Get all cameras"""
        self.cursor.execute("""
            SELECT c.id, c.camera_index, s.name, c.location, c.status
            FROM cameras c
            LEFT JOIN sections s ON c.section_id = s.id
            ORDER BY c.camera_index
        """)
        return self.cursor.fetchall()
    
    def get_active_cameras(self):
        """Get active cameras with section info"""
        self.cursor.execute("""
            SELECT c.id, c.camera_index, s.name, c.location, s.id
            FROM cameras c
            JOIN sections s ON c.section_id = s.id
            WHERE c.status = 'active'
            ORDER BY c.camera_index
        """)
        return self.cursor.fetchall()
    
    def delete_camera(self, camera_id):
        """Delete a camera"""
        self.cursor.execute("DELETE FROM cameras WHERE id = ?", (camera_id,))
        self.conn.commit()
    
    # Student operations
    def add_student(self, name, registration_no, section_id, model_path):
        """Add a new student"""
        model_path_blob = model_path.encode('utf-8')
        self.cursor.execute("""
            INSERT INTO students (name, registration_no, section_id, face_encoding)
            VALUES (?, ?, ?, ?)
        """, (name, registration_no, section_id, model_path_blob))
        self.conn.commit()
    
    def check_registration_exists(self, registration_no):
        """Check if registration number exists"""
        self.cursor.execute("SELECT id FROM students WHERE registration_no = ?", (registration_no,))
        return self.cursor.fetchone() is not None
    
    def get_all_students(self):
        """Get all students with their section info"""
        self.cursor.execute("""
            SELECT s.id, s.name, s.registration_no, s.section_id, s.face_encoding, sec.name
            FROM students s
            JOIN sections sec ON s.section_id = sec.id
        """)
        return self.cursor.fetchall()
    
    # Attendance operations
    def record_attendance(self, student_id, section_id, camera_id):
        """Record attendance"""
        self.cursor.execute("""
            INSERT INTO attendance (student_id, section_id, camera_id, status)
            VALUES (?, ?, ?, 'present')
        """, (student_id, section_id, camera_id))
        
        self.cursor.execute("""
            UPDATE students SET last_seen = CURRENT_TIMESTAMP WHERE id = ?
        """, (student_id,))
        
        self.conn.commit()
    
    # Unauthorized access operations
    def log_unauthorized_access(self, student_id, registration_no, expected_section, actual_section, screenshot_path):
        """Log unauthorized access attempt"""
        self.cursor.execute("""
            INSERT INTO unauthorized_access 
            (student_id, registration_no, expected_section, actual_section, screenshot_path)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, registration_no, expected_section, actual_section, screenshot_path))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def mark_email_sent(self, log_id):
        """Mark email as sent for unauthorized access log"""
        self.cursor.execute("""
            UPDATE unauthorized_access SET email_sent = 1 WHERE id = ?
        """, (log_id,))
        self.conn.commit()
    
    def get_unauthorized_logs(self, limit=100):
        """Get unauthorized access logs"""
        self.cursor.execute("""
            SELECT id, registration_no, expected_section, actual_section, 
                   timestamp, screenshot_path, email_sent
            FROM unauthorized_access
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        return self.cursor.fetchall()
    
    def get_attendance_by_date(self, date):
        """Get all attendance records for a specific date"""
        self.cursor.execute('''
            SELECT s.name, s.registration_no, sec.name, a.timestamp, 
                   COALESCE(c.location, 'Unknown')
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN sections sec ON s.section_id = sec.id
            LEFT JOIN cameras c ON a.camera_id = c.id
            WHERE DATE(a.timestamp) = ?
            ORDER BY a.timestamp DESC
        ''', (date,))
        return self.cursor.fetchall()
    
    def get_attendance_by_section(self, section_id, date_from, date_to):
        """Get attendance records for a section within date range"""
        self.cursor.execute('''
            SELECT s.name, s.registration_no, DATE(a.timestamp), 
                   TIME(a.timestamp), COALESCE(c.location, 'Unknown')
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            LEFT JOIN cameras c ON a.camera_id = c.id
            WHERE s.section_id = ? 
            AND DATE(a.timestamp) BETWEEN ? AND ?
            ORDER BY a.timestamp DESC
        ''', (section_id, date_from, date_to))
        return self.cursor.fetchall()
    
    def get_attendance_by_student(self, registration_no, date_from, date_to):
        """Get attendance records for a specific student"""
        self.cursor.execute('''
            SELECT DATE(a.timestamp), TIME(a.timestamp), 
                   sec.name, COALESCE(c.location, 'Unknown')
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN sections sec ON s.section_id = sec.id
            LEFT JOIN cameras c ON a.camera_id = c.id
            WHERE s.registration_no = ?
            AND DATE(a.timestamp) BETWEEN ? AND ?
            ORDER BY a.timestamp DESC
        ''', (registration_no, date_from, date_to))
        return self.cursor.fetchall()
    
    def get_unauthorized_logs(self):
        """Get all unauthorized access logs"""
        self.cursor.execute('''
            SELECT id, student_id, registration_no, expected_section, 
                   actual_section, timestamp, screenshot_path, email_sent
            FROM unauthorized_access
            ORDER BY timestamp DESC
        ''')
        return self.cursor.fetchall()
    
    def get_unauthorized_log_by_id(self, log_id):
        """Get specific unauthorized log by ID"""
        self.cursor.execute('''
            SELECT id, student_id, registration_no, expected_section, 
                   actual_section, timestamp, screenshot_path, email_sent
            FROM unauthorized_access
            WHERE id = ?
        ''', (log_id,))
        return self.cursor.fetchone()
    
    def get_student_name_by_id(self, student_id):
        """Get student name by ID"""
        self.cursor.execute('SELECT name FROM students WHERE id = ?', (student_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 'Unknown'
    
    def clear_unauthorized_logs(self):
        """Clear all unauthorized access logs"""
        self.cursor.execute('DELETE FROM unauthorized_access')
        self.conn.commit()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
