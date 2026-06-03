export default function QuizCard({ question, value, onChange }) {
  return (
    <div className="card quiz-card">
      <h3>{question.question}</h3>
      <div className="options">
        {Object.entries(question.options).map(([key, option]) => (
          <label key={key} className="option">
            <input
              type="radio"
              name={question.question_id}
              value={key}
              checked={value === key}
              onChange={() => onChange(question.question_id, key)}
            />
            <span>
              <strong>{key}.</strong> {option}
            </span>
          </label>
        ))}
      </div>
    </div>
  );
}