from flask import Flask, jsonify
import threading
from cv_attendance import track_attendance

app = Flask(__name__)

@app.route('/api/start-attendance', methods=['POST'])
def start_attendance():
    """
    API Endpoint to trigger the Computer Vision attendance tracker.
    Runs in a background thread so it doesn't block the Flask server.
    """
    try:
        thread = threading.Thread(target=track_attendance)
        thread.daemon = True
        thread.start()
        return jsonify({"message": "Computer Vision Attendance Tracking started successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({"status": "Online", "module": "AI Classroom Analytics System"})

if __name__ == "__main__":
    print("Starting AI Classroom Analytics Backend...")
    app.run(host='0.0.0.0', port=5000, debug=True)
