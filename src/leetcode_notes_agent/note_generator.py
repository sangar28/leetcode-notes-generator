"""Generate validated DSA notes from a LeetCode problem and Java solution."""

import json
from enum import Enum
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


class UserSolutionType(str, Enum):
    """Classifications for the submitted Java solution."""

    OPTIMAL = "OPTIMAL"
    BRUTE_FORCE = "BRUTE_FORCE"
    SUBOPTIMAL = "SUBOPTIMAL"
    INCORRECT = "INCORRECT"


class ProblemInformation(BaseModel):
    """Basic details about the LeetCode problem."""

    problem_number: str
    problem_name: str
    difficulty: str
    topics: list[str]
    leetcode_url: str


class BruteForce(BaseModel):
    idea: str
    algorithm: str
    java_code: str
    dry_run: str
    time_complexity: str
    space_complexity: str


class OptimalApproach(BaseModel):
    """Details of the selected optimal solution."""

    idea: str
    algorithm: str
    java_code: str
    dry_run: str
    time_complexity: str
    space_complexity: str


class GeneratedNotes(BaseModel):
    """Validated notes generated for a LeetCode problem."""

    problem_information: ProblemInformation

    intuition: str
    user_solution_type: UserSolutionType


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

    return _parse_notes(response, problem, leetcode_url, java_solution)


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
    print("=" * 80)
    print(f"Problem Statement Length : {len(problem.problem_statement)}")
    print(f"Examples Length         : {len(json.dumps(problem.examples))}")
    print(f"Constraints Length      : {len(json.dumps(problem.constraints))}")
    print(f"Java Solution Length    : {len(java_solution)}")
    print(f"Prompt Length           : {len(prompt_template)}")
    print("=" * 80)
    return prompt_template


def _parse_notes(
    response: str,
    problem: LeetCodeProblem,
    leetcode_url: str,
    java_solution: str,
) -> GeneratedNotes:
    """Parse and validate the JSON returned by the AI client."""
    try:
        
        data: Any = json.loads(_strip_json_code_fence(response))
    except json.JSONDecodeError as error:
        raise InvalidNotesJSONError("The AI response was not valid JSON.") from error

    if not isinstance(data, dict):
        raise NotesValidationError("The AI response must be a JSON object.")

    try:
        data["problem_information"] = ProblemInformation(
            problem_number=str(problem.number),
            problem_name=problem.name,
            difficulty=problem.difficulty,
            topics=problem.topics,
            leetcode_url=leetcode_url,
        )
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


def _strip_json_code_fence(response: str) -> str:
    """Return JSON content when a model wraps the response in a Markdown fence."""
    stripped_response = response.strip()
    lines = stripped_response.splitlines()

    if (
        len(lines) >= 2
        and lines[0].strip().lower() in {"```", "```json"}
        and lines[-1].strip() == "```"
    ):
        return "\n".join(lines[1:-1]).strip()

    return stripped_response
