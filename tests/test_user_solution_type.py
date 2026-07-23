import os
import unittest

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("GEMINI_MODEL", "test-model")
os.environ.setdefault("NOTION_TOKEN", "test-token")
os.environ.setdefault("NOTION_DATABASE_ID", "test-database")

from pydantic import ValidationError

from leetcode_notes_agent.leetcode import LeetCodeProblem
from leetcode_notes_agent.note_generator import (
    GeneratedNotes,
    UserSolutionType,
)


def notes_payload(user_solution_type: str) -> dict:
    return {
        "problem_information": {
            "problem_number": "1",
            "problem_name": "Example",
            "difficulty": "Easy",
            "topics": ["Array"],
            "leetcode_url": "https://leetcode.com/problems/example/",
        },
        "intuition": "Use the supplied structure.",
        "user_solution_type": user_solution_type,
        "brute_force": {
            "idea": "Try every candidate.",
            "algorithm": "1. Try every candidate.",
            "java_code": "class BruteForce {}",
            "dry_run": "Example",
            "time_complexity": "O(n^2)",
            "space_complexity": "O(1)",
        },
        "optimal": {
            "idea": "Use a map.",
            "algorithm": "1. Use a map.",
            "java_code": "class Optimal {}",
            "dry_run": "Example",
            "time_complexity": "O(n)",
            "space_complexity": "O(n)",
        },
        "common_mistakes": [],
        "key_takeaways": [],
        "problem": LeetCodeProblem(
            number=1,
            name="Example",
            difficulty="Easy",
            topics=["Array"],
            problem_statement="Example problem.",
            examples=[],
            constraints=[],
        ),
        "java_solution": "class Submitted {}",
    }


class UserSolutionTypeValidationTests(unittest.TestCase):
    def test_accepts_each_allowed_solution_type(self) -> None:
        for solution_type in UserSolutionType:
            notes = GeneratedNotes.model_validate(notes_payload(solution_type.value))

            self.assertIs(notes.user_solution_type, solution_type)

    def test_rejects_unknown_solution_type(self) -> None:
        with self.assertRaises(ValidationError):
            GeneratedNotes.model_validate(notes_payload("UNKNOWN"))


if __name__ == "__main__":
    unittest.main()
