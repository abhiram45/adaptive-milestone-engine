"""Map quiz score to difficulty."""
from config.settings import MIN_DIFFICULTY, MAX_DIFFICULTY


class DifficultyMapper:
    @staticmethod
    def score_to_difficulty(normalized_score: float) -> int:
        score = round(normalized_score)

        if score < MIN_DIFFICULTY:
            return MIN_DIFFICULTY
        if score > MAX_DIFFICULTY:
            return MAX_DIFFICULTY
        return score

