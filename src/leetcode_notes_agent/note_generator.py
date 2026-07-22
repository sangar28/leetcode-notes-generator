"""Generate validated DSA notes from a LeetCode problem and Java solution."""

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from .ai import AIClient
from .leetcode import LeetCodeProblem


PROMPT_TEMPLATE_PATH = (
    Path(__file__).resolve().parents[2] / "prompts" / "generate_notes.md"
)


class NotesGenerationError(RuntimeError):
    """Base exception for generated-note failures."""


class InvalidNotesJSONError(NotesGenerationError):
    """Raised when the AI response is not valid JSON."""


class MissingNotesFieldError(NotesGenerationError):
    """Raised when a required field is missing from generated notes."""


class NotesValidationError(NotesGenerationError):
    """Raised when generated notes do not match the required structure."""


class ProblemInformation(BaseModel):
    """Basic details about the LeetCode problem."""

    problem_number: str
    problem_name: str
    difficulty: str
    topics: list[str]
    leetcode_url: str


class BruteForce(BaseModel):
    """Details of a brute-force solution."""

    idea: str
    algorithm: str
    time_complexity: str
    space_complexity: str


class OptimalApproach(BaseModel):
    """Details of the selected optimal solution."""

    idea: str
    algorithm: str
    dry_run: str
    time_complexity: str
    space_complexity: str


class GeneratedNotes(BaseModel):
    """Validated notes generated for a LeetCode problem."""

    problem_information: ProblemInformation

    intuition: str
    approach: str

    brute_force: BruteForce
    optimal: OptimalApproach

    common_mistakes: list[str]
    key_takeaways: list[str]

    # NEW
    problem: LeetCodeProblem
    java_solution: str


def generate_notes(
    problem: LeetCodeProblem,
    leetcode_url: str,
    java_solution: str,
) -> GeneratedNotes:
    """Generate and validate DSA notes for a problem and Java solution."""
    prompt_template = _load_prompt_template()
    prompt = _build_prompt(
        prompt_template=prompt_template,
        problem=problem,
        leetcode_url=leetcode_url,
        java_solution=java_solution,
    )
    ai_client = AIClient()
    response = ai_client.generate(prompt)
    
    # print("=" * 80)
    # print(response)
    # print("=" * 80)

    return _parse_notes(response, problem, java_solution)


def _load_prompt_template() -> str:
    """Read the note-generation prompt template from the project."""
    return PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8")


def _build_prompt(
    prompt_template: str,
    problem: LeetCodeProblem,
    leetcode_url: str,
    java_solution: str,
) -> str:
    """Replace template placeholders with the supplied problem data."""
    problem_information = {
        "problem_number": str(problem.number),
        "problem_name": problem.name,
        "difficulty": problem.difficulty,
        "topics": problem.topics,
        "leetcode_url": leetcode_url,
    }
    replacements = {
        "{{problem_information}}": json.dumps(problem_information, ensure_ascii=False),
        "{{leetcode_url}}": leetcode_url,
        "{{problem_statement}}": problem.problem_statement,
        "{{examples}}": json.dumps(problem.examples, ensure_ascii=False),
        "{{constraints}}": json.dumps(problem.constraints, ensure_ascii=False),
        "{{java_solution}}": java_solution,
    }

    for placeholder, value in replacements.items():
        prompt_template = prompt_template.replace(placeholder, value)

    return prompt_template


def _parse_notes(
    response: str,
    problem: LeetCodeProblem,
    java_solution: str,
) -> GeneratedNotes:
    """Parse and validate the JSON returned by the AI client."""
    try:
        data: Any = json.loads(response)
    except json.JSONDecodeError as error:
        raise InvalidNotesJSONError("The AI response was not valid JSON.") from error

    if not isinstance(data, dict):
        raise NotesValidationError("The AI response must be a JSON object.")

    try:
        data["problem"] = problem
        data["java_solution"] = java_solution
        return GeneratedNotes.model_validate(data)
    except ValidationError as error:
        if any(issue["type"] == "missing" for issue in error.errors()):
            raise MissingNotesFieldError(
                "The AI response is missing one or more required fields."
            ) from error
        raise NotesValidationError(
            "The AI response did not match the required notes structure."
        ) from error
