 # Face Recognition Integrated Attendance System 
  
This desktop application provides a face-recognition workflow for recording classroom attendance.

● It uses Python's Tkinter for the interface, OpenCV for face detection and recognition, and CSV files for local
student and attendance records.

● Faculty can register students by capturing face samples, train the local recognition model, and start an
attendance session with a webcam.
 
● Provides real-time attendance logs on the main screen for easier monitoring.

## Project structure

The Tkinter interface lives in `main.py`. Reusable application components are organized under
`attendance_system/`: filesystem configuration, CSV repositories, password storage, and face-recognition
operations are separated so they can be maintained and tested independently.

## Run locally

Use Python 3.11 or 3.12. Install the runtime dependencies and launch the desktop application:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

The app requires a local webcam and a graphical desktop session. On first launch, create the application
password. New student records are stored in the ignored `StudentDetails/students.csv`; the tracked
`StudentDetails/StudentDetails.csv` is read as a legacy data source and is not modified. Both the legacy
`SERIAL NO.,ID,NAME` format and the application's `id,name` format are supported. Generated models,
credentials, attendance logs, and newly captured face images stay local and are excluded from Git.

## Tests and CI

Run the standard-library unit tests with:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions compiles the Python sources and runs the unit tests on pushes and pull requests for Python
3.11 and 3.12.

## Biometric data

Face images and attendance records are sensitive personal data. Keep generated records local, restrict access
to the machine and its data directory, and obtain appropriate consent before collecting or using biometric
data. Existing sample images and CSVs remain tracked repository assets; the ignore rules prevent new runtime
captures and generated records from being added accidentally.


# SCREENSHOTS
MAIN SCREEN:

![Screenshot 2024-08-30 201010](https://github.com/user-attachments/assets/f118a2c4-6bef-4bc2-bc52-3c16e8020b23)

TAKING ATTENDANCE:

![p1](https://github.com/user-attachments/assets/32715f5d-c70b-40cf-a3b1-6354da91c41f)


SHOWING ATTENDANCE TAKEN:
![Screenshot 2024-08-30 202212](https://github.com/user-attachments/assets/0efa64a2-b0bf-4d0e-b298-4a9f30634be4)


Attendance Report: Summary and Notifications.

![Screenshot 2024-08-30 202304](https://github.com/user-attachments/assets/09ffd7d8-c63d-455d-a83b-05cf8e5c5f60)
![Screenshot 2024-08-30 202316](https://github.com/user-attachments/assets/81aaae5b-3e95-4246-a33c-09873b10c77c)![Screenshot 2024-09-04 140557](https://github.com/user-attachments/assets/ebf63a07-9e57-4f1d-afd6-7cc35be1c405)

