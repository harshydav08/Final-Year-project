"""
Camera Recognition Module
Handles camera selection and real-time face recognition
"""

import tkinter as tk
from tkinter import ttk, messagebox


class CameraRecognition:
    """Camera recognition interface"""
    
    def __init__(self, root, db_manager, face_rec_manager, email_handler, config, on_back):
        self.root = root
        self.db = db_manager
        self.face_rec = face_rec_manager
        self.email_handler = email_handler
        self.config = config
        self.on_back = on_back
        
        self.camera_var = None
        self.camera_dict = {}
    
    def show_camera_selection(self):
        """Show camera selection for recognition"""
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
        
        title_label = tk.Label(top_bar, text="Start Recognition", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        subtitle_label = tk.Label(top_bar, text="Select camera for attendance", 
                                font=('Segoe UI', 10), 
                                fg='#b8d4f1', bg='#1e3a5f')
        subtitle_label.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Get cameras
        cameras = self.db.get_active_cameras()
        
        if not cameras:
            # No cameras card
            error_card = tk.Frame(content_frame, bg='#ffffff', relief='flat', bd=0,
                                highlightbackground='#e0e0e0', highlightthickness=1)
            error_card.pack(pady=80, padx=100)
            
            tk.Label(error_card, text="⚠️", 
                    font=('Segoe UI', 60), 
                    bg='#ffffff').pack(pady=(30, 10))
            
            tk.Label(error_card, text="No Cameras Configured", 
                    font=('Segoe UI', 18, 'bold'), 
                    bg='#ffffff', fg='#d63031').pack(pady=10)
            
            tk.Label(error_card, text="Please configure cameras in Admin Panel first", 
                    font=('Segoe UI', 10), 
                    bg='#ffffff', fg='#7f8c8d').pack(pady=(5, 30))
            
            tk.Button(error_card, text="← Back", 
                     font=('Segoe UI', 11),
                     bg='#95a5a6', fg='white',
                     width=15, height=2,
                     relief='flat', cursor='hand2',
                     activebackground='#7f8c8d',
                     command=self.on_back).pack(pady=(10, 30))
            return
        
        # Camera selection card
        select_card = tk.Frame(content_frame, bg='#ffffff', relief='flat', bd=0,
                             highlightbackground='#e0e0e0', highlightthickness=1)
        select_card.pack(pady=60, padx=100)
        
        # Icon
        icon_label = tk.Label(select_card, text="📹", 
                            font=('Segoe UI', 60), 
                            bg='#ffffff')
        icon_label.pack(pady=(30, 10))
        
        # Title
        tk.Label(select_card, text="Select Camera", 
                font=('Segoe UI', 18, 'bold'), 
                bg='#ffffff', fg='#2c3e50').pack(pady=10)
        
        # Instructions
        tk.Label(select_card, text="Choose a camera to start monitoring attendance", 
                font=('Segoe UI', 10), 
                bg='#ffffff', fg='#7f8c8d').pack(pady=5)
        
        # Camera dropdown
        self.camera_var = tk.StringVar()
        self.camera_dict = {}
        
        for cam in cameras:
            cam_id, cam_idx, section_name, location, section_id = cam
            label = f"Camera {cam_idx} - {section_name} ({location})"
            self.camera_dict[label] = {
                'cam_id': cam_id, 
                'cam_idx': cam_idx, 
                'section_id': section_id, 
                'section_name': section_name,
                'location': location
            }
        
        camera_frame = tk.Frame(select_card, bg='#ffffff')
        camera_frame.pack(pady=20, padx=40)
        
        camera_combo = ttk.Combobox(camera_frame, textvariable=self.camera_var,
                                   values=list(self.camera_dict.keys()),
                                   state='readonly',
                                   font=('Segoe UI', 11), width=45)
        camera_combo.pack(pady=10, ipady=5)
        
        # Buttons
        btn_frame = tk.Frame(select_card, bg='#ffffff')
        btn_frame.pack(pady=(20, 30))
        
        tk.Button(btn_frame, text="Cancel", 
                 font=('Segoe UI', 11),
                 bg='#b2bec3', fg='#2d3436',
                 width=15, height=2,
                 relief='flat', cursor='hand2',
                 activebackground='#a1acb3',
                 command=self.on_back).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="▶ Start Recognition", 
                 font=('Segoe UI', 11, 'bold'),
                 bg='#00b894', fg='white',
                 width=18, height=2,
                 relief='flat', cursor='hand2',
                 activebackground='#00a383',
                 command=self._start_recognition).pack(side='right', padx=10)
    
    def _start_recognition(self):
        """Start recognition with section verification"""
        camera_label = self.camera_var.get()
        if not camera_label:
            messagebox.showerror("Error", "Please select a camera!")
            return
        
        camera_info = self.camera_dict[camera_label]
        
        # Get all students with their sections
        students_data = self.db.get_all_students()
        
        if not students_data:
            messagebox.showerror("Error", "No trained students found!\nPlease add and train students first.")
            return
        
        # Define callbacks
        def on_recognized(student, camera):
            """Called when student is recognized and authorized"""
            # Record attendance
            self.db.record_attendance(student['id'], camera['section_id'], camera['cam_id'])
            print(f"✓ Attendance recorded: {student['name']} ({student['reg_no']})")
        
        def on_unauthorized(face_image, student, expected_section, camera):
            """Called when student is recognized but unauthorized"""
            # Capture screenshot
            screenshot_path = self.face_rec.capture_screenshot(face_image, student['name'])
            
            # Log to database
            log_id = self.db.log_unauthorized_access(
                student['id'],
                student['reg_no'],
                expected_section,
                student['section_name'],
                screenshot_path
            )
            
            # Send email alert
            email_sent = self.email_handler.send_unauthorized_alert(
                student, expected_section, screenshot_path, camera
            )
            
            if email_sent:
                self.db.mark_email_sent(log_id)
            
            print(f"⚠ Unauthorized access: {student['name']} in {expected_section} (Expected: {student['section_name']})")
        
        def on_error(error_message):
            """Called when error occurs"""
            messagebox.showerror("Error", error_message)
        
        # Start recognition
        self.face_rec.start_recognition(
            camera_info,
            students_data,
            self.db,
            on_recognized,
            on_unauthorized,
            on_error
        )
        
        # Show info message
        messagebox.showinfo("Recognition Started", 
                          f"Face recognition is now running for:\n\n"
                          f"Camera: {camera_info['cam_idx']}\n"
                          f"Section: {camera_info['section_name']}\n"
                          f"Location: {camera_info['location']}\n\n"
                          f"Press ESC in the camera window to stop.")
