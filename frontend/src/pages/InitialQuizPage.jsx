import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getInitialQuiz, submitInitialQuiz } from "../api/quizApi";
import QuizCard from "../components/QuizCard";

export default function InitialQuizPage() {
  const navigate = useNavigate();
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadQuiz = async () => {
      try {
        const data = await getInitialQuiz();
        setQuiz(data);
      } catch (err) {
        setError(err?.response?.data?.detail || err.message || "Failed to load quiz");
      } finally {
        setLoading(false);
      }
    };
    loadQuiz();
  }, []);

  const handleAnswerChange = (questionId, value) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const handleSubmit = async () => {
    try {
      setSubmitting(true);
      setError("");
      const response = await submitInitialQuiz(answers);
      navigate("/milestone", { state: response });
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Failed to submit quiz");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="page">Loading initial quiz...</div>;
  if (!quiz) return <div className="page">No quiz available.</div>;

  return (
    <div className="page">
      <h1>Initial Quiz</h1>
      <p className="subtitle">{quiz.topic}</p>

      {quiz.questions.map((question) => (
        <QuizCard
          key={question.question_id}
          question={question}
          value={answers[question.question_id]}
          onChange={handleAnswerChange}
        />
      ))}

      <button className="button" onClick={handleSubmit} disabled={submitting}>
        {submitting ? "Submitting..." : "Submit Quiz"}
      </button>

      {error && <div className="error">{error}</div>}
    </div>
  );
}