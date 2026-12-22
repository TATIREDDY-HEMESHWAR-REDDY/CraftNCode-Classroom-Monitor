import React, { useEffect, useState } from 'react';
import axios from 'axios';

const API = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const Results = () => {
  const [entries, setEntries] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    axios
      .get(`${API}/api/attendance`)
      .then((res) => setEntries(res.data.entries))
      .catch(() => setError('Backend is not reachable'));
  }, []);

  return (
    <div className="results">
      <h1>Results</h1>
      <h2>Attendance</h2>
      {error && <p>{error}</p>}
      {!error && entries.length === 0 && <p>No attendance logged yet.</p>}
      <ul>
        {entries.map((entry) => (
          <li key={entry}>{entry}</li>
        ))}
      </ul>
      <p>Engagement and curriculum charts are saved by the backend as engagement_report.png and curriculum_report.png.</p>
    </div>
  );
};

export default Results;
