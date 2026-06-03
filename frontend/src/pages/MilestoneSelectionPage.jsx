import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { setMilestone } from "../api/courseApi";
import api from "../api/courseApi";

export default function MilestoneSelectionPage() {
  const navigate = useNavigate();
  const location = useLocation();
  
  const [profile, setProfile] = useState(null);
  const [targetLevel, setTargetLevel] = useState(1);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    // 1. Check if profile results were passed in through Router state
    if (location.state) {
      const data = location.state;
      setProfile(data);
      // Default recommended next milestone is min(10, current_level + 2)
      setTargetLevel(Math.min(10, (data.current_level || 1) + 2));
      setLoading(false);
    } else {
      // 2. Fetch the state from the backend if router state is not present
      const fetchProfile = async () => {
        try {
          const response = await api.get("/state");
          setProfile(response.data);
          setTargetLevel(Math.min(10, (response.data.current_level || 1) + 2));
        } catch (err) {
          setError("Could not load learner profile. Make sure a diagnostic quiz was submitted.");
        } finally {
          setLoading(false);
        }
      };
      fetchProfile();
    }
  }, [location]);

  const handleLaunch = async () => {
    const maxAllowed = profile.current_level + 2;
    if (targetLevel > maxAllowed) {
      setError(`Safety Constraint violated: You cannot select a milestone higher than ${maxAllowed} to preserve a smooth learning curve!`);
      return;
    }
    
    try {
      setSubmitting(true);
      setError("");
      await setMilestone(targetLevel);
      navigate("/learning-path");
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Failed to set target milestone.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="page dark-theme">Loading diagnostic analysis...</div>;
  if (!profile) return <div className="page dark-theme"><div className="error">{error || "No profile data."}</div></div>;

  const currentLevel = profile.current_level || 1;
  const maxAllowedMilestone = Math.min(10, currentLevel + 2);

  // Generate options up to level 10
  const options = [];
  for (let i = 1; i <= 10; i++) {
    const isRecommended = i === maxAllowedMilestone;
    const isLocked = i > maxAllowedMilestone;
    options.push({ level: i, recommended: isRecommended, locked: isLocked });
  }

  return (
    <div className="page dark-theme">
      <div className="premium-header">
        <h1>Your Learning Profile Analysis</h1>
        <p className="subtitle">Conceptual diagnostic results and next milestone targets</p>
      </div>

      <div className="grid-container">
        {/* Scorecard Widget */}
        <div className="card rating-card">
          <h2>Current Evaluation</h2>
          <div className="radial-level">
            <span className="level-number">{currentLevel}</span>
            <span className="level-total">/ 10</span>
          </div>
          <p className="level-label">Evaluated Skill Rating</p>
        </div>

        {/* Strengths & Weaknesses profile */}
        <div className="card profile-analysis-card">
          <h2>Conceptual Breakdown</h2>
          
          <div className="concept-section">
            <h3>🟢 Mastered Strengths</h3>
            {profile.strengths && profile.strengths.length > 0 ? (
              <div className="tags-container">
                {profile.strengths.map((s, idx) => (
                  <span key={idx} className="tag tag-strength">{s}</span>
                ))}
              </div>
            ) : (
              <p className="empty-text">No prior strengths identified yet.</p>
            )}
          </div>

          <div className="concept-section">
            <h3>🔴 Critical Concept Gaps</h3>
            {profile.weaknesses && profile.weaknesses.length > 0 ? (
              <div className="tags-container">
                {profile.weaknesses.map((w, idx) => (
                  <span key={idx} className="tag tag-weakness">{w}</span>
                ))}
              </div>
            ) : (
              <p className="empty-text">Excellent! No severe gaps identified.</p>
            )}
          </div>

          <div className="concept-section">
            <h3>🟡 Areas for Reinforcement</h3>
            {profile.improvement_areas && profile.improvement_areas.length > 0 ? (
              <div className="tags-container">
                {profile.improvement_areas.map((i, idx) => (
                  <span key={idx} className="tag tag-improvement">{i}</span>
                ))}
              </div>
            ) : (
              <p className="empty-text">No partial masteries identified.</p>
            )}
          </div>
        </div>
      </div>

      {/* Target Milestone Picker */}
      <div className="card milestone-picker-card">
        <h2>Define Your Next Milestone Target</h2>
        <p className="description">
          To maintain a smooth and pedagogical learning curve, you cannot select a milestone more than 
          {" "}<strong>+2 levels</strong> higher than your current level.
        </p>

        <div className="milestone-selector">
          <label htmlFor="milestone-select">Target Milestone level:</label>
          <select
            id="milestone-select"
            value={targetLevel}
            onChange={(e) => {
              setTargetLevel(Number(e.target.value));
              setError("");
            }}
            disabled={submitting}
          >
            {options.map((opt) => (
              <option 
                key={opt.level} 
                value={opt.level} 
                disabled={opt.locked}
              >
                Level {opt.level} {opt.recommended ? "(Recommended Next Step)" : ""} {opt.locked ? "(Locked - Too Steep)" : ""}
              </option>
            ))}
          </select>
        </div>

        <button 
          className="button launch-button" 
          onClick={handleLaunch} 
          disabled={submitting}
        >
          {submitting ? "Building Curriculum..." : "Launch Personalized Learning Path"}
        </button>

        {error && <div className="error mt-4">{error}</div>}
      </div>
    </div>
  );
}
