import os
import threading

from flask import Flask, jsonify
from flask_cors import CORS

import cv_attendance

app = Flask(__name__)
CORS(app, origins=os.getenv("FRONTEND_ORIGIN", "http://localhost:3000"))

# One background job of each kind at a time.
JOBS = {}
JOBS_LOCK = threading.Lock()


def start_job(name, target):
    with JOBS_LOCK:
        job = JOBS.get(name)
        if job and job.is_alive():
            return False
        JOBS[name] = threading.Thread(target=target, daemon=True)
        JOBS[name].start()
        return True


def run_engagement():
    from engagement import detect_engagement  # needs a microphone (PyAudio)
    detect_engagement()


@app.route('/api/start-attendance', methods=['POST'])
def start_attendance():
    """
    API Endpoint to trigger the Computer Vision attendance tracker.
    Runs in a background thread so it doesn't block the Flask server.
    """
    if not start_job("attendance", cv_attendance.track_attendance):
        return jsonify({"error": "Attendance tracking is already running"}), 409
    return jsonify({"message": "Computer Vision Attendance Tracking started successfully!"})


@app.route('/api/start-engagement', methods=['POST'])
def start_engagement():
    if not start_job("engagement", run_engagement):
        return jsonify({"error": "Engagement tracking is already running"}), 409
    return jsonify({"message": "Engagement tracking started. Say 'class started' to begin."})


@app.route('/api/attendance', methods=['GET'])
def attendance():
    entries = []
    if os.path.exists(cv_attendance.LOG_PATH):
        with open(cv_attendance.LOG_PATH) as f:
            entries = [line.strip() for line in f if line.strip()]
    return jsonify({"entries": entries})


@app.route('/api/status', methods=['GET'])
def status():
    recognizer, names = cv_attendance.load_model()
    return jsonify({
        "status": "Online",
        "module": "AI Classroom Analytics System",
        "model_trained": recognizer is not None,
        "students": len(names),
        "running": sorted(name for name, job in JOBS.items() if job.is_alive()),
    })


if __name__ == "__main__":
    print("Starting AI Classroom Analytics Backend...")
    # Local only, debugger off: the Werkzeug debugger allows code execution if exposed.
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", 5000)),
            debug=os.getenv("FLASK_DEBUG") == "1")
