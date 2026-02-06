"""
Email Handler Module
Handles sending email notifications for unauthorized access
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime
import os


class EmailHandler:
    """Handles email notifications"""
    
    def __init__(self, config):
        self.config = config
        self.smtp_config = config['email']
    
    def send_unauthorized_alert(self, student, expected_section, screenshot_path, camera_info):
        """
        Send email alert for unauthorized access
        Args:
            student: Student information dict
            expected_section: Expected section name
            screenshot_path: Path to screenshot
            camera_info: Camera information dict
        Returns: True if email sent successfully, False otherwise
        """
        try:
            # Get HOD email from department config
            dept_code = student['section_name'].split('-')[0][-2:]  # Extract dept from section
            hod_email = None
            
            for code, dept_info in self.config['departments'].items():
                if code.lower() == dept_code.lower():
                    hod_email = dept_info['hod_email']
                    break
            
            if not hod_email or hod_email == "hod@example.com":
                print("HOD email not configured!")
                return False
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_config['sender_email']
            msg['To'] = hod_email
            msg['Subject'] = f"⚠️ ALERT: Unauthorized Student Access Detected"
            
            # Email body
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background-color: #f8d7da; padding: 20px; border-left: 5px solid #dc3545;">
                    <h2 style="color: #721c24;">🚨 Unauthorized Access Alert</h2>
                </div>
                
                <div style="padding: 20px;">
                    <h3>Student Details:</h3>
                    <ul>
                        <li><strong>Name:</strong> {student['name']}</li>
                        <li><strong>Registration No:</strong> {student['reg_no']}</li>
                        <li><strong>Assigned Section:</strong> {student['section_name']}</li>
                        <li><strong>Attempted Section:</strong> {expected_section}</li>
                    </ul>
                    
                    <h3>Incident Details:</h3>
                    <ul>
                        <li><strong>Time:</strong> {timestamp}</li>
                        <li><strong>Location:</strong> {camera_info.get('location', 'N/A')}</li>
                        <li><strong>Camera:</strong> Camera {camera_info['cam_idx']}</li>
                    </ul>
                    
                    <p style="background-color: #fff3cd; padding: 10px; border-left: 3px solid #ffc107;">
                        <strong>⚠️ Action Required:</strong> Please verify this access attempt and take necessary action.
                    </p>
                    
                    <p style="color: #6c757d; font-size: 12px; margin-top: 30px;">
                        This is an automated alert from the Student Identification System.<br>
                        Screenshot of the incident is attached.
                    </p>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Attach screenshot
            if os.path.exists(screenshot_path):
                with open(screenshot_path, 'rb') as f:
                    img = MIMEImage(f.read())
                    img.add_header('Content-Disposition', 'attachment', 
                                 filename=os.path.basename(screenshot_path))
                    msg.attach(img)
            
            # Send email
            with smtplib.SMTP(self.smtp_config['smtp_server'], self.smtp_config['smtp_port']) as server:
                server.starttls()
                server.login(self.smtp_config['sender_email'], self.smtp_config['sender_password'])
                server.send_message(msg)
            
            print(f"Alert email sent to {hod_email}")
            return True
        
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    def test_email_config(self):
        """Test email configuration"""
        try:
            with smtplib.SMTP(self.smtp_config['smtp_server'], self.smtp_config['smtp_port']) as server:
                server.starttls()
                server.login(self.smtp_config['sender_email'], self.smtp_config['sender_password'])
            return True, "Email configuration is valid"
        except Exception as e:
            return False, f"Email configuration error: {str(e)}"
