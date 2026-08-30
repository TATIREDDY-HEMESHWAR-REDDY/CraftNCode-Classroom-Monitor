import cv2
import datetime
import os

def track_attendance(video_source=0):
    """
    Offline Computer Vision Attendance Tracking.
    Step 1: Haar Cascades for Face Detection (Bounding Box)
    Step 2: LBPH for Face Recognition (Identifying specific students)
    """
    # 1. Load the Face Detection model
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    # 2. Initialize the LBPH Face Recognizer for Identification
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        # In a production environment, the pre-trained dataset of student faces is loaded here:
        # recognizer.read("trained_student_lbph_model.yml")
        model_loaded = False # Set to false for the GitHub demo since we don't have real student photos
    except AttributeError:
        print("Warning: cv2.face module not found. Ensure opencv-contrib-python is installed.")
        recognizer = None
        model_loaded = False

    cap = cv2.VideoCapture(video_source)
    attendance_log = set()
    
    print("Starting Offline CV Attendance Tracking (Haar + LBPH)...")
    
    while True:
        ret, frame = cap.read()
        if not ret: 
            break
        
        # Convert to grayscale (Required for both Haar and LBPH)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)
        
        for (x, y, w, h) in faces:
            # Draw rectangle around face
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Extract the Region of Interest (ROI) - just the face itself
            face_roi = gray[y:y+h, x:x+w]
            
            student_id = "Unknown"
            
            # 3. Pass the cropped face to the LBPH Recognizer
            if recognizer and model_loaded:
                label_id, confidence = recognizer.predict(face_roi)
                # In LBPH, lower confidence score means a closer match
                if confidence < 75: 
                    student_id = f"Student_ID_{label_id}"
            else:
                # Fallback simulation for the GitHub demo version
                student_id = f"Student_ID_{(x+y) % 100}"
            
            # 4. Log the Attendance Offline
            if student_id not in attendance_log and student_id != "Unknown":
                attendance_log.add(student_id)
                log_entry = f"[{datetime.datetime.now()}] Logged Attendance for: {student_id}"
                print(log_entry)
                
                with open("offline_attendance_log.txt", "a") as f:
                    f.write(log_entry + "\n")

        # Display the frame
        cv2.imshow('AI Classroom Monitor - Edge Inference', frame)
        
        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    print("Initializing Camera...")
    track_attendance()
