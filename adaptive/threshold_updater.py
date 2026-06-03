"""Update difficulty based on a threshold rule."""

from typing import Any, Dict

from config.settings import MAX_DIFFICULTY, MIN_DIFFICULTY

def apply_threshold_update(old_difficulty: int, post_score: int, threshold: int) -> Dict[str, Any]:
    """Increase or decrease difficulty by one based on threshold crossing."""
    new_difficulty = old_difficulty + 1 if post_score >= threshold else old_difficulty - 1
    new_difficulty = max(0, min(10, new_difficulty))
    return {
        "old_difficulty": old_difficulty,
        "post_quiz_score": post_score,
        "threshold": threshold,
        "new_difficulty": new_difficulty,
    }
    
class ThresholdUpdater:
    @staticmethod
    def update_difficulty(
        old_difficulty: int,
        post_score: float,
        threshold: float,
    ) -> Dict[str, Any]:
        if post_score >= threshold:
            new_difficulty = min(MAX_DIFFICULTY, old_difficulty + 1)
            rule = "score >= threshold => difficulty + 1"
        else:
            new_difficulty = max(MIN_DIFFICULTY, old_difficulty - 1)
            rule = "score < threshold => difficulty - 1"

        return {
            "old_difficulty": old_difficulty,
            "post_score": post_score,
            "threshold": threshold,
            "new_difficulty": new_difficulty,
            "update_rule": rule,
        }

