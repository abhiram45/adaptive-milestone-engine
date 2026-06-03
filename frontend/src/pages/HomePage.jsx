import { useNavigate } from "react-router-dom";
import { useState } from "react";
import TopicForm from "../components/TopicForm";
import { startCourse } from "../api/courseApi";

export default function HomePage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleStart = async (topic) => {
    try {
      setLoading(true);
      setError("");
      await startCourse(topic);
      navigate("/quiz/initial");
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Failed to start course");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>Adaptive Course Engine</h1>
      <p className="subtitle">
        Personalized learning using quizzes, generated lessons, and YouTube-based content.
      </p>
      <TopicForm onSubmit={handleStart} loading={loading} />
      {error && <div className="error">{error}</div>}
    </div>
  );
}