"""
Face Recognition Module
Handles face detection, training, and recognition
"""

import cv2
import numpy as np
import os
from datetime import datetime
import threading


class FaceRecognitionManager:
    """Manages face recognition operations"""
    
    def __init__(self, config):
        self.config = config
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def capture_face_images(self, registration_no, target_images=30, callback=None):
        """
        Capture face images for training
        Args:
            registration_no: Student registration number
            target_images: Number of images to capture
            callback: Function to call with progress updates
        Returns: Number of images captured
        """
        student_dir = f"student_images/{registration_no}"
        os.makedirs(student_dir, exist_ok=True)
        
        cap = cv2.VideoCapture(0)
        count = 0
        
        try:
            while count < target_images:
                ret, frame = cap.read()
                if not ret:
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                    face_img = gray[y:y+h, x:x+w]
                    
                    img_path = f"{student_dir}/face_{count}.jpg"
                    cv2.imwrite(img_path, face_img)
                    count += 1
                    
                    if callback:
                        callback(count)
                    
                    cv2.putText(frame, f'Captured: {count}/{target_images}', (10, 30), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    if count >= target_images:
                        break
                
                cv2.imshow(f'Capturing - Press ESC to stop', frame)
                
                if cv2.waitKey(1) & 0xFF == 27 or count >= target_images:
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
        
        return count
    
    def train_model(self, registration_no):
        """
        Train face recognition model for a student
        Args:
            registration_no: Student registration number
        Returns: Path to saved model file
        """
        student_dir = f"student_images/{registration_no}"
        
        if not os.path.exists(student_dir):
            raise FileNotFoundError(f"No images found for {registration_no}")
        
        face_samples = []
        labels = []
        image_files = [f for f in os.listdir(student_dir) if f.endswith('.jpg')]
        
        if len(image_files) == 0:
            raise ValueError("No valid images found for training")
        
        for img_file in image_files:
            img_path = os.path.join(student_dir, img_file)
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            
            if img is not None:
                img = cv2.resize(img, (100, 100))
                face_samples.append(img)
                labels.append(1)
        
        if not face_samples:
            raise ValueError("No valid face samples found")
        
        # Train recognizer
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(face_samples, np.array(labels))
        
        # Save model
        model_path = f"models/{registration_no}_model.yml"
        os.makedirs("models", exist_ok=True)
        recognizer.save(model_path)
        
        return model_path
    
    def start_recognition(self, camera_info, students_data, db_manager, 
                         on_recognized, on_unauthorized, on_error):
        """
        Start face recognition in a separate thread
        Args:
            camera_info: Dictionary with camera details
            students_data: List of student data from database
            db_manager: Database manager instance
            on_recognized: Callback for recognized student
            on_unauthorized: Callback for unauthorized access
            on_error: Callback for errors
        """
        def recognition_thread():
            try:
                # Load recognizers
                recognizers = {}
                student_info = {}
                
                for student_id, name, reg_no, section_id, model_path_blob, section_name in students_data:
                    try:
                        model_path = model_path_blob.decode('utf-8')
                        if os.path.exists(model_path):
                            recognizer = cv2.face.LBPHFaceRecognizer_create()
                            recognizer.read(model_path)
                            recognizers[student_id] = recognizer
                            student_info[student_id] = {
                                'id': student_id,
                                'name': name,
                                'reg_no': reg_no,
                                'section_id': section_id,
                                'section_name': section_name
                            }
                    except Exception as e:
                        print(f"Error loading model for {reg_no}: {e}")
                
                if not recognizers:
                    on_error("No valid models found!")
                    return
                
                cap = cv2.VideoCapture(camera_info['cam_idx'])
                expected_section_id = camera_info['section_id']
                expected_section_name = camera_info['section_name']
                
                last_attendance = {}
                cooldown_minutes = self.config['system']['attendance_cooldown_minutes']
                tolerance = self.config['system']['recognition_tolerance']
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                    
                    for (x, y, w, h) in faces:
                        face_roi = gray[y:y+h, x:x+w]
                        face_roi = cv2.resize(face_roi, (100, 100))
                        
                        best_match_id = None
                        best_confidence = float('inf')
                        
                        # Try all recognizers
                        for student_id, recognizer in recognizers.items():
                            try:
                                label, confidence = recognizer.predict(face_roi)
                                print(f"Student ID {student_id}: confidence = {confidence}")
                                if confidence < best_confidence:
                                    best_confidence = confidence
                                    best_match_id = student_id
                            except Exception as e:
                                print(f"Error predicting for student {student_id}: {e}")
                                continue
                        
                        # Check if recognized
                        print(f"Best match: ID={best_match_id}, confidence={best_confidence}, tolerance={tolerance}")
                        if best_match_id and best_confidence < tolerance:
                            student = student_info[best_match_id]
                            
                            # Check if correct section
                            if student['section_id'] == expected_section_id:
                                # Authorized
                                color = (0, 255, 0)  # Green
                                label = f"{student['name']} - Authorized"
                                
                                # Check cooldown
                                current_time = datetime.now()
                                last_time = last_attendance.get(best_match_id)
                                
                                if not last_time or (current_time - last_time).seconds > (cooldown_minutes * 60):
                                    on_recognized(student, camera_info)
                                    last_attendance[best_match_id] = current_time
                            else:
                                # Unauthorized
                                color = (0, 0, 255)  # Red
                                label = f"{student['name']} - UNAUTHORIZED"
                                on_unauthorized(frame[y:y+h, x:x+w], student, expected_section_name, camera_info)
                        else:
                            color = (255, 255, 0)  # Yellow - Unknown
                            label = "Unknown"
                        
                        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                        cv2.putText(frame, label, (x, y-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                    
                    # Display info
                    cv2.putText(frame, f"Camera: {camera_info['section_name']}", (10, 30),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    cv2.imshow(f"Recognition - {camera_info['section_name']} (Press ESC to stop)", frame)
                    
                    if cv2.waitKey(1) & 0xFF == 27:
                        break
                
                cap.release()
                cv2.destroyAllWindows()
            
            except Exception as e:
                on_error(f"Recognition failed: {str(e)}")
        
        threading.Thread(target=recognition_thread, daemon=True).start()
    
    def capture_screenshot(self, face_image, student_name):
        """
        Capture and save screenshot of unauthorized access
        Returns: Path to saved screenshot
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        screenshot_dir = self.config['system']['unauthorized_screenshot_folder']
        os.makedirs(screenshot_dir, exist_ok=True)
        
        screenshot_path = f"{screenshot_dir}/{student_name}_{timestamp}.jpg"
        cv2.imwrite(screenshot_path, face_image)
        
        return screenshot_path
