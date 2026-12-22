# AI Classroom Analytics System

A classroom monitoring system built at CraftNCode. It takes attendance offline with face recognition, measures how quickly students answer the teacher's questions, and tracks which parts of the curriculum were covered, all from a laptop camera and microphone.

## Features

**Offline attendance (`backend/cv_attendance.py`)**
- Haar cascade face detection, then LBPH face recognition. A match needs an LBPH distance below 75; anything else is `Unknown` and is not logged.
- Each recognised student is written once per session to `offline_attendance_log.txt`, so it works with no network.
- Train it from a folder of photos, one subfolder per student: `faces/<student_id>/*.jpg`.

**Engagement (`backend/engagement.py`)**
- Listens for the teacher's question, times the student's reply, and marks it HIGH if it comes within 7 seconds, otherwise LOW (no reply within 30 s counts as LOW).
- Phrases like "can you explain" are marked as attentive moments.
- Saves a Matplotlib chart of response times against the 7 s threshold to `engagement_report.png`.

**Curriculum coverage (`backend/curriculum_tracker.py`)**
- Transcribes the lecture and checks which curriculum subtopics were said (whole phrases, so "for" alone doesn't count as "for loop").
- Saves a covered/pending pie chart with the remaining subtopics to `curriculum_report.png`.

**Flask API + React dashboard**
- `POST /api/start-attendance`, `POST /api/start-engagement` (one run of each at a time), `GET /api/attendance`, `GET /api/status`.

Speech is transcribed with the `SpeechRecognition` package's Google recognizer, so the engagement and curriculum parts need internet; attendance does not.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
PyAudio needs PortAudio first (`sudo apt install portaudio19-dev` on Debian/Ubuntu).

## Run

Train the face model, then start the camera (press `q` to stop):
```bash
cd backend
python cv_attendance.py train faces/
python cv_attendance.py run
```

Engagement and curriculum tracking:
```bash
python engagement.py          # say "class started", ask questions, "ok ended", "class ended"
python curriculum_tracker.py  # say "stop the class" to finish and get the report
```

API and dashboard:
```bash
python app.py                 # http://127.0.0.1:5000
cd ../frontend && npm install && npm start
```

## Tests

```bash
python -m pytest -q backend/tests
```
14 tests: LBPH training and recognition, unknown faces, the once-per-session log, the 7-second rule, whole-word keyword matching, curriculum phrase matching, both charts, and the API.
