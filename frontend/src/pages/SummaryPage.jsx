import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getCourseSummary } from "../api/summaryApi";

export default function SummaryPage() {
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const data = await getCourseSummary();
        setSummary(data);
      } catch (err) {
        setError(err?.response?.data?.detail || err.message || "Failed to load summary");
      }
    };
    load();
  }, []);

  const handleNextMilestone = () => {
    // Navigate back to the milestone selection page to set the next target!
    navigate("/milestone");
  };

  if (error) return <div className="page dark-theme"><div className="error">{error}</div></div>;
  if (!summary) return <div className="page dark-theme">Loading milestone results...</div>;

  const latest = summary.latest_milestone || {};
  const history = summary.milestone_history || [];

  return (
    <div className="page dark-theme">
      <div className="premium-header">
        <h1>Milestone Journey Completed!</h1>
        <p className="subtitle">Topic: {summary.topic}</p>
      </div>

      {/* Latest Evaluation Summary */}
      <div className="card rating-card-large">
        <h2>Latest Milestone Report</h2>
        <div className="scorecard-container">
          <div className="score-badge">
            <span className="badge-title">Assessment Score</span>
            <span className="badge-value">{latest.post_score !== undefined ? latest.post_score.toFixed(1) : "0.0"}</span>
            <span className="badge-total">/ 10</span>
          </div>

          <div className="score-details">
            <p><strong>Starting Level:</strong> Level {latest.start_level}</p>
            <p><strong>Target Level:</strong> Level {latest.target_level}</p>
            <p><strong>New Skill Rating:</strong> Level {summary.current_level}</p>
          </div>
        </div>

        {latest.report && (
          <div className="report-box">
            <h3>📝 Pedagogical Assessment</h3>
            <p>{latest.report}</p>
          </div>
        )}
      </div>

      {/* Journey Progression History */}
      {history.length > 0 && (
        <div className="card history-card">
          <h2>Your Journey History</h2>
          <div className="table-responsive">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Milestone</th>
                  <th>Starting Level</th>
                  <th>Target Level</th>
                  <th>Assessment Score</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {history.map((h) => (
                  <tr key={h.milestone_id}>
                    <td>Milestone #{h.milestone_id}</td>
                    <td>Level {h.start_level}</td>
                    <td>Level {h.target_level}</td>
                    <td className="score-cell">{h.post_score.toFixed(2)} / 10</td>
                    <td><span className="badge-completed">Completed</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Loop call to action */}
      <div className="card loop-cta-card">
        <h2>Ready for Your Next Skill Upgrade?</h2>
        <p>
          You are currently rated at <strong>Level {summary.current_level}</strong>. 
          Keep expanding your knowledge base and reach level 10!
        </p>
        <button className="button next-milestone-button" onClick={handleNextMilestone}>
          Choose Next Milestone Target
        </button>
      </div>
    </div>
  );
}