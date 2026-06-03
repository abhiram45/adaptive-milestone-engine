import { useState } from "react";

export default function TopicForm({ onSubmit, loading }) {
  const [topic, setTopic] = useState("ALL of Linear Algebra in 7 minutes");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!topic.trim()) return;
    onSubmit(topic.trim());
  };

  return (
    <form className="card form-card" onSubmit={handleSubmit}>
      <h2>Start a Course</h2>
      <label className="label">Topic</label>
      <input
        className="input"
        value={topic}
        onChange={(e) => setTopic(e.target.value)}
        placeholder="Enter a topic"
      />
      <button className="button" type="submit" disabled={loading}>
        {loading ? "Starting..." : "Start Course"}
      </button>
    </form>
  );
}