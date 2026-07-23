import os
import unittest

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("GEMINI_MODEL", "test-model")
os.environ.setdefault("NOTION_TOKEN", "test-token")
os.environ.setdefault("NOTION_DATABASE_ID", "test-database")

from leetcode_notes_agent.notion import NotionClient
from leetcode_notes_agent.note_generator import GeneratedNotes, UserSolutionType
from test_user_solution_type import notes_payload


SUBMITTED_CODE = "class Submitted {}"
BRUTE_FORCE_CODE = "class BruteForce {}"
OPTIMAL_CODE = "class Optimal {}"


class NotionRenderingTests(unittest.TestCase):
    def _rendered_code(self, solution_type: UserSolutionType) -> list[str]:
        notes = GeneratedNotes.model_validate(notes_payload(solution_type.value))
        client = NotionClient.__new__(NotionClient)
        blocks = client._build_blocks(notes)

        return [
            block["code"]["rich_text"][0]["text"]["content"]
            for block in blocks
            if block["type"] == "code"
            and block["code"]["rich_text"][0]["text"]["content"]
            in {SUBMITTED_CODE, BRUTE_FORCE_CODE, OPTIMAL_CODE}
        ]

    def test_optimal_uses_submitted_code_for_optimal(self) -> None:
        self.assertEqual(
            self._rendered_code(UserSolutionType.OPTIMAL),
            [BRUTE_FORCE_CODE, SUBMITTED_CODE],
        )

    def test_brute_force_uses_submitted_code_for_brute_force(self) -> None:
        self.assertEqual(
            self._rendered_code(UserSolutionType.BRUTE_FORCE),
            [SUBMITTED_CODE, OPTIMAL_CODE],
        )

    def test_suboptimal_uses_generated_approach_code(self) -> None:
        self.assertEqual(
            self._rendered_code(UserSolutionType.SUBOPTIMAL),
            [BRUTE_FORCE_CODE, OPTIMAL_CODE, SUBMITTED_CODE],
        )

    def test_incorrect_uses_generated_approach_code(self) -> None:
        self.assertEqual(
            self._rendered_code(UserSolutionType.INCORRECT),
            [BRUTE_FORCE_CODE, OPTIMAL_CODE, SUBMITTED_CODE],
        )


if __name__ == "__main__":
    unittest.main()
