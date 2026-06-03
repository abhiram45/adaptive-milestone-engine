from typing import Any, Dict, List
from llm.qwen_client import QwenClient


class QuizEvaluator:
    @staticmethod
    def evaluate(quiz: Dict[str, Any], submission: Dict[str, Any]) -> Dict[str, Any]:
        questions = quiz.get("questions", [])
        submitted_answers = submission.get("answers", {})

        max_score = len(questions)
        raw_score = 0
        results = []

        for q in questions:
            qid = q["question_id"]
            correct = q["correct_answer"]
            user_answer = submitted_answers.get(qid)

            is_correct = user_answer == correct
            if is_correct:
                raw_score += 1

            results.append(
                {
                    "question_id": qid,
                    "submitted_answer": user_answer,
                    "correct_answer": correct,
                    "is_correct": is_correct,
                    "explanation": q.get("explanation", ""),
                }
            )

        normalized = round((raw_score / max_score) * 10, 2) if max_score > 0 else 0.0

        return {
            "quiz_id": quiz.get("quiz_id"),
            "raw_score": raw_score,
            "max_score": max_score,
            "normalized_score_0_to_10": normalized,
            "results": results,
        }

    @staticmethod
    def analyze_profile(topic: str, quiz: Dict[str, Any], score: Dict[str, Any]) -> Dict[str, List[str]]:
        questions = quiz.get("questions", [])
        results = score.get("results", [])
        
        results_str = ""
        for i, q in enumerate(questions):
            res = results[i]
            user_ans = res.get("submitted_answer", "No answer")
            corr_ans = res.get("correct_answer")
            is_corr = "CORRECT" if res.get("is_correct") else "INCORRECT"
            
            results_str += (
                f"Question: {q['question']}\n"
                f"Options: {q['options']}\n"
                f"User Answer: {user_ans} (Correct Answer: {corr_ans}) -> {is_corr}\n"
                f"Explanation context: {q.get('explanation', '')}\n\n"
            )

        system = (
            "You are an expert pedagogical analyst. "
            "Return ONLY valid JSON. "
            "Analyze user test results to map conceptual strengths and weaknesses."
        )

        user = f"""
Analyze the user's test performance on the topic "{topic}".
Here are the detailed question results:

{results_str}

Please translate these question results into high-level conceptual categories. 
Provide conceptual names (e.g. "Matrix Multiplications", "Null Space Axioms") rather than question titles.

Return ONLY JSON in this exact structure:
{{
  "strengths": ["string"],
  "weaknesses": ["string"],
  "improvement_areas": ["string"]
}}
"""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        
        client = QwenClient()
        response = client.chat_json(messages)
        
        return {
            "strengths": response.get("strengths", []),
            "weaknesses": response.get("weaknesses", []),
            "improvement_areas": response.get("improvement_areas", []),
        }
