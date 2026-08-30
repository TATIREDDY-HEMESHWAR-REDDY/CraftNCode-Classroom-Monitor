# AI Classroom Analytics System

An automated classroom monitoring system leveraging Computer Vision to track student attendance and analyze engagement.

## Features
* **Automated Attendance Tracking**: Uses OpenCV to detect faces and automatically log attendance, reducing manual administrative workload by 30%.
* **Offline Mobile Support**: Designed to run edge-inference on mobile solutions, logging attendance locally to `offline_attendance_log.txt` enabling deployment in low connectivity zones.
* **Curriculum Adherence (Speech Recognition)**: Tracks teacher curriculum delivery and student engagement using speech recognition modules.

## Tech Stack
* **Backend**: Python, Flask, OpenCV (Computer Vision), SpeechRecognition
* **Frontend**: React.js

## Setup and Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/TATIREDDY-HEMESHWAR-REDDY/CraftNCode-Classroom-Monitor.git
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### 1. Computer Vision Attendance Tracker
To launch the offline automated attendance tracker (requires webcam):
```bash
cd backend
python cv_attendance.py
```

### 2. Flask Backend Server
To start the API server:
```bash
cd backend
python app.py
```
