import argparse
import datetime
import os

import cv2
import numpy as np

# Offline Computer Vision Attendance Tracking.
# Step 1: Haar Cascades for Face Detection (Bounding Box)
# Step 2: LBPH for Face Recognition (Identifying specific students)

CONFIDENCE_THRESHOLD = 75   # LBPH distance: lower means a closer match
FACE_SIZE = (200, 200)      # every face is resized to this before training/recognition
MODEL_PATH = "trained_student_lbph_model.yml"
LABELS_PATH = "trained_student_labels.txt"
LOG_PATH = "offline_attendance_log.txt"


def load_detector():
    return cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def detect_faces(detector, gray):
    return detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))


def prepare(face_gray):
    return cv2.equalizeHist(cv2.resize(face_gray, FACE_SIZE))


def train_from_folder(faces_dir, detector=None, model_path=MODEL_PATH, labels_path=LABELS_PATH):
    """Train LBPH from faces/<student_id>/*.jpg and save the model.

    If a photo contains a detectable face, only the face is used; otherwise the whole
    image is treated as an already-cropped face.
    """
    detector = detector or load_detector()
    images, labels, names = [], [], []
    for label, student_id in enumerate(sorted(os.listdir(faces_dir))):
        folder = os.path.join(faces_dir, student_id)
        if not os.path.isdir(folder):
            continue
        names.append(student_id)
        for file in sorted(os.listdir(folder)):
            gray = cv2.imread(os.path.join(folder, file), cv2.IMREAD_GRAYSCALE)
            if gray is None:
                continue
            faces = detect_faces(detector, gray)
            if len(faces):
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                gray = gray[y:y + h, x:x + w]
            images.append(prepare(gray))
            labels.append(len(names) - 1)
    if len(set(labels)) < 1:
        raise ValueError(f"No face images found in {faces_dir}")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(images, np.array(labels))
    recognizer.write(model_path)
    with open(labels_path, "w") as f:
        f.write("\n".join(names))
    return recognizer, names


def load_model(model_path=MODEL_PATH, labels_path=LABELS_PATH):
    if not (os.path.exists(model_path) and os.path.exists(labels_path)):
        return None, []
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(model_path)
    with open(labels_path) as f:
        names = f.read().splitlines()
    return recognizer, names


def identify(recognizer, names, face_gray, threshold=CONFIDENCE_THRESHOLD):
    """Return (student_id or 'Unknown', confidence)."""
    if recognizer is None:
        return "Unknown", None
    label_id, confidence = recognizer.predict(prepare(face_gray))
    if confidence < threshold and 0 <= label_id < len(names):
        return names[label_id], confidence
    return "Unknown", confidence


class AttendanceLog:
    """Writes each recognised student once per session to a local file (works offline)."""

    def __init__(self, path=LOG_PATH):
        self.path = path
        self.seen = set()

    def mark(self, student_id):
        if student_id == "Unknown" or student_id in self.seen:
            return False
        self.seen.add(student_id)
        with open(self.path, "a") as f:
            f.write(f"[{datetime.datetime.now()}] Logged Attendance for: {student_id}\n")
        return True


def track_attendance(video_source=0, show=True, stop_event=None):
    detector = load_detector()
    recognizer, names = load_model()
    if recognizer is None:
        print("No trained model found. Run `python cv_attendance.py train faces/` first; "
              "until then every face is Unknown and nothing is logged.")
    log = AttendanceLog()
    cap = cv2.VideoCapture(video_source)
    print("Starting Offline CV Attendance Tracking (Haar + LBPH)...")

    while not (stop_event and stop_event.is_set()):
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        for (x, y, w, h) in detect_faces(detector, gray):
            student_id, confidence = identify(recognizer, names, gray[y:y + h, x:x + w])
            if log.mark(student_id):
                print(f"Logged attendance for {student_id} (confidence {confidence:.1f})")
            color = (0, 200, 0) if student_id != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, student_id, (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        if show:
            cv2.imshow("AI Classroom Monitor - Edge Inference", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):  # Press 'q' to quit
                break

    cap.release()
    if show:
        cv2.destroyAllWindows()
    return sorted(log.seen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Offline face recognition attendance")
    sub = parser.add_subparsers(dest="cmd")
    t = sub.add_parser("train", help="train from faces/<student_id>/*.jpg")
    t.add_argument("faces_dir")
    r = sub.add_parser("run", help="start the camera (default)")
    r.add_argument("--source", default="0", help="camera index or video file")
    args = parser.parse_args()

    if args.cmd == "train":
        _, names = train_from_folder(args.faces_dir)
        print(f"Trained on {len(names)} students: {', '.join(names)}")
    else:
        src = getattr(args, "source", "0")
        track_attendance(int(src) if src.isdigit() else src)
