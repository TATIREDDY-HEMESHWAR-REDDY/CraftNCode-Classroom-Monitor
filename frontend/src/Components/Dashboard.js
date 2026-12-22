import React from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const API = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const Dashboard = () => {
  const navigate = useNavigate();

  const start = async (path) => {
    try {
      const response = await axios.post(`${API}${path}`);
      alert(response.data.message);
    } catch (error) {
      alert(error.response?.data?.error || 'Backend is not reachable');
    }
  };

  return (
    <div className="dashboard">
      <button onClick={() => start('/api/start-attendance')}>Start Attendance</button>
      <button onClick={() => start('/api/start-engagement')}>Start Engagement Tracking</button>
      <button onClick={() => navigate('/results')}>View Results</button>
    </div>
  );
};

export default Dashboard;
