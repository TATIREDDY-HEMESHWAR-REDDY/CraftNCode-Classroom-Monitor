# Classroom Monitoring System (CraftNCode)

## 🎯 Overview
This project, developed during the CraftNCode hackathon, is an AI-powered Classroom Monitoring System. It employs Computer Vision and Deep Learning to assess student engagement by processing live or recorded video feeds, calculating the ratio of attentive students in realtime.

## 🚀 Key Features
- **Facial Feature Detection**: Leverages OpenCV (Haar Cascades / Dlib) to detect faces and eye alignment to infer attentiveness.
- **Real-Time Analytics Dashboard**: Tracks and visualizes student engagement metrics over time.
- **RESTful Architecture**: 
  - A robust backend to handle video stream processing and AI inferences.
  - A responsive frontend interface for teachers and administrators to view the aggregated analytics.
- **Automated Reporting**: Summarizes the "Average Attentiveness" at the end of a session or over a 5-minute rolling window.

## 🛠️ Technology Stack
- **AI/CV Models**: OpenCV, Python (via backend scripts)
- **Backend API**: Node.js/Express (or Python Flask/Django depending on deployment preference)
- **Frontend**: React.js / HTML & CSS

## 💻 How to Run

### 1. Backend API & AI Processor
Navigate to the `backend` directory, install requirements, and run the server. Check the specific `package.json` or `requirements.txt` for exact dependencies.
```bash
cd backend
# Example: npm run dev OR python app.py 
```

### 2. Analytics Dashboard (Frontend)
Open another terminal pane, navigate to `frontend`, install dependencies, and start the UI server.
```bash
cd frontend
npm install
npm start
# Dashboard will load at http://localhost:3000
```
