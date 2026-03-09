import React from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const Dashboard = () => {
  const navigate = useNavigate();

  const runCode1 = async () => {
    try {
      const response = await axios.post('http://localhost:5000/run_code1');
      alert(response.data.message);
    } catch (error) {
      alert(error.response.data.error);
    }
  };

  const runCode2 = async () => {
    try {
      const response = await axios.post('http://localhost:5000/run_code2');
      alert(response.data.message);
    } catch (error) {
      alert(error.response.data.error);
    }
  };

  return (
    <div className="dashboard">
      <button onClick={runCode1}>Run Code 1</button>
      <button onClick={runCode2}>Run Code 2</button>
      <button onClick={() => navigate('/results')}>View Results</button>
    </div>
  );
};

export default Dashboard;
