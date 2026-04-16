# Student Identification System

An Advanced Student Identification and Attendance System built with Python, Tkinter, OpenCV, and SQLite.

This project is designed for institutional use where attendance is marked through face recognition, with role-based access, section-wise camera mapping, and unauthorized access alerts.

## Features

- Role-based login system (Admin, HOD, Dy. HOD)
- Student registration and section management
- Camera-to-section configuration
- Real-time face recognition attendance marking
- Unauthorized student detection and screenshot logging
- Email alerts for unauthorized access
- Attendance and reporting modules
- Local SQLite database (no separate DB server required)

## Tech Stack

- Python 3.x
- Tkinter (desktop GUI)
- OpenCV
- NumPy
- Pillow
- Pandas
- SQLite

## Project Structure

	.
	|- run.py
	|- config.json
	|- requirements.txt
	|- app/
	|  |- main.py
	|  |- config.py
	|  |- core/
	|  |- database/
	|  |- gui/
	|  |- utils/
	|- models/
	|- student_images/
	|- unauthorized_students/
	|- add_test_camera.py

## Prerequisites

1. Windows is recommended (because this is a desktop camera-based app).
2. Python 3.10 or above.
3. Working webcam(s).

## Installation

1. Clone or download this project.
2. Open terminal in the project root folder.
3. Install required packages:

	pip install -r requirements.txt

## Configuration

All configuration is stored in config.json.

Update the following before production use:

- Email sender credentials in email section
- Department and authority emails in departments section
- Default admin credentials in default_admin section
- System options such as recognition tolerance and max cameras

Important security note:

- Do not keep real email passwords inside version-controlled files for public repositories.
- Change default admin username and password before deployment.

## Run the Application

Use either command:

	python run.py

or

	python -m app.main

The application opens a desktop login window.

Default login (if not changed in config):

- Username: admin
- Password: admin123

## First-Time Setup Flow

After first login as admin:

1. Add sections and time slots from admin panel.
2. Add students and train their face data.
3. Add and map cameras to sections.
4. Start recognition from dashboard.

## Quick Camera Test Script

The project includes add_test_camera.py for quick testing with laptop webcam index 0.

Run:

	python add_test_camera.py

This script tries to map camera index 0 to section 8CS-A.
If section 8CS-A does not exist, create it first from admin panel.

## Data and Storage

- SQLite database file: students.db (auto-created)
- Trained model files: models/
- Captured student images: student_images/
- Unauthorized screenshots: unauthorized_students/

Keep backups of the above for safety.

## Deployment (Low-Hassle Option)

Because this is a desktop GUI + local camera app, easiest deployment is:

1. Deploy on a dedicated Windows PC in college/lab.
2. Keep camera(s) connected to that machine.
3. Run app at startup or manually before classes.

Optional packaging as EXE:

1. Install PyInstaller:

	pip install pyinstaller

2. Build executable:

	pyinstaller --onefile --windowed run.py

3. Test the generated EXE from dist folder.

When sharing EXE, also provide config.json and required data folders.

## Troubleshooting

1. Camera not opening:
- Verify webcam is connected and not used by another app.
- Check configured camera index in camera setup.

2. Face not recognized:
- Ensure student images/model are trained correctly.
- Improve lighting and camera angle.

3. Email not sent:
- Verify SMTP server, port, sender email, and app password.
- Ensure network allows SMTP.

4. Module import errors:
- Reinstall dependencies with pip install -r requirements.txt.

## Future Improvements

- Move secrets to environment variables
- Add multi-machine synchronization
- Add web dashboard for centralized reports
- Add Docker support for easier environment setup

## License

Use this project according to your institution guidelines.

## Author

Final Year Project - Student Identification System
