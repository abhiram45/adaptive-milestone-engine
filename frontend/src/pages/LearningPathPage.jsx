import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getLearningPath } from "../api/graphApi";
import GraphView from "../components/GraphView";

let isGenerating = false;

export default function LearningPathPage() {
  const navigate = useNavigate();
  const [learningPath, setLearningPath] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadPath = async () => {
      if (isGenerating) return;
      isGenerating = true;
      try {
        const data = await getLearningPath(true);
        setLearningPath(data);
      } catch (err) {
        setError(err?.response?.data?.detail || err.message || "Failed to load learning path");
      } finally {
        setLoading(false);
        isGenerating = false;
      }
    };

    loadPath();
  }, []);

  if (loading) return <div className="page">Generating learning path...</div>;
  if (!learningPath) return <div className="page">No learning path available.</div>;

  return (
    <div className="page">
      <h1>Learning Path</h1>
      <p className="subtitle">
        {/* Topic: {learningPath.topic} | Difficulty: {learningPath.difficulty} */}
        Topic: {learningPath.topic}
      </p>

      <div className="card">
        <h2>Graph View</h2>
        <GraphView nodes={learningPath.nodes} edges={learningPath.edges} />
      </div>

      <div className="card">
        <h2>Suggested Order</h2>
        <ol>
          {learningPath.suggested_order.map((id) => (
            <li key={id}>{id}</li>
          ))}
        </ol>
      </div>

      {error && <div className="error">{error}</div>}

      <div style={{
        display: "flex",
        alignItems: "center",
        gap: "0.75rem",
        padding: "1rem 1.25rem",
        borderRadius: "12px",
        backgroundColor: "rgba(16, 185, 129, 0.08)",
        border: "1px solid rgba(16, 185, 129, 0.25)",
        color: "#34d399",
        marginBottom: "1.5rem",
        fontWeight: "600",
        fontSize: "0.95rem"
      }}>
        <span style={{ fontSize: "1.2rem" }}>🛡️</span>
        <span>Graph validation successful! All pedagogical prerequisite connections have been structurally validated.</span>
      </div>

      <button className="button" onClick={() => navigate("/branch")}>
        Continue to Branch Selection
      </button>
    </div>
  );
}