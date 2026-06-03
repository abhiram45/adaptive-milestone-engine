import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import QuizCard from "../components/QuizCard";
import { getPostQuiz, submitPostQuiz } from "../api/postQuizApi";

export default function PostQuizPage() {
  const navigate = useNavigate();
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const data = await getPostQuiz();
        setQuiz(data);
      } catch (err) {
        setError(err?.response?.data?.detail || err.message || "Failed to load post quiz");
      }
    };
    load();
  }, []);

  const handleAnswerChange = (questionId, value) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const handleSubmit = async () => {
    try {
      setSubmitting(true);
      setError("");
      await submitPostQuiz(answers);
      navigate("/summary");
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Failed to submit post quiz");
    } finally {
      setSubmitting(false);
    }
  };

  if (error) return <div className="page"><div className="error">{error}</div></div>;
  if (!quiz) return <div className="page">Loading post quiz...</div>;

  return (
    <div className="page">
      <h1>Post-Course Quiz</h1>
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
        {submitting ? "Submitting..." : "Submit Post Quiz"}
      </button>
    </div>
  );
}