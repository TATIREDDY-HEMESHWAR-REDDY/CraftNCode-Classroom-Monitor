import cv2
import datetime
import os

def track_attendance(video_source=0):
    """
    Simulated Computer Vision Attendance Tracking.
    Uses OpenCV Haar Cascades to detect faces and log attendance.
    Designed to run offline on edge devices (mobile solutions).
    """
    # Load the pre-trained face detection model
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    cap = cv2.VideoCapture(video_source)
    attendance_log = set()
    
    print("Starting Offline CV Attendance Tracking...")
    
    while True:
        ret, frame = cap.read()
        if not ret: 
            break
        
        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)
        
        for (x, y, w, h) in faces:
            # Draw rectangle around face
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # In a full implementation, this would pass the face ROI to a model like FaceNet.
            # Here we simulate an ID based on bounding box coordinates for demonstration.
            simulated_student_id = f"Student_ID_{x % 100}"
            
            if simulated_student_id not in attendance_log:
                attendance_log.add(simulated_student_id)
                log_entry = f"[{datetime.datetime.now()}] Logged Attendance for: {simulated_student_id}"
                print(log_entry)
                
                # Write to local file for offline syncing capability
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
    # Note: Ensure opencv-python is installed (pip install opencv-python)
    print("Initializing Camera...")
    # track_attendance() # Uncomment to run locally
