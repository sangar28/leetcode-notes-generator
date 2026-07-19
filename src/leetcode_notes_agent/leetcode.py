"""Fetch structured problem information from LeetCode."""

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

import requests


LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"
REQUEST_TIMEOUT_SECONDS = 10

QUESTION_QUERY = """
query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId
    title
    difficulty
    topicTags {
      name
    }
    content
  }
}
"""


class InvalidLeetCodeURLError(ValueError):
    """Raised when a URL is not a valid LeetCode problem URL."""


class ProblemNotFoundError(ValueError):
    """Raised when LeetCode cannot find a problem for the supplied URL."""


class LeetCodeRequestError(RuntimeError):
    """Raised when LeetCode cannot return a valid problem response."""


@dataclass
class LeetCodeProblem:
    """Structured information returned for one LeetCode problem."""

    number: int
    name: str
    difficulty: str
    topics: list[str]
    problem_statement: str
    examples: list[str]
    constraints: list[str]


class _ProblemHTMLParser(HTMLParser):
    """Convert LeetCode problem HTML into readable plain text lines."""

    def __init__(self) -> None:
        """Initialize the parser with an empty text buffer."""
        super().__init__()
        self._parts: list[str] = []

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        """Add line breaks for HTML elements that separate content."""
        if tag in {"br", "div", "p", "pre", "li", "h1", "h2", "h3", "h4"}:
            self._parts.append("\n")

        if tag == "li":
            self._parts.append("- ")

    def handle_endtag(self, tag: str) -> None:
        """Finish block elements on a new line."""
        if tag in {"div", "p", "pre", "li", "h1", "h2", "h3", "h4"}:
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        """Store text content found in the problem HTML."""
        self._parts.append(data)

    def get_text(self) -> str:
        """Return the collected content with tidy line spacing."""
        text = "".join(self._parts)
        lines = [line.strip() for line in text.splitlines()]
        return "\n".join(line for line in lines if line)


def fetch_problem(problem_url: str) -> LeetCodeProblem:
    """Fetch and return structured information for a LeetCode problem URL.

    Args:
        problem_url: A URL such as ``https://leetcode.com/problems/two-sum/``.

    Raises:
        InvalidLeetCodeURLError: If the URL is not a LeetCode problem URL.
        ProblemNotFoundError: If no problem exists for the URL's slug.
        LeetCodeRequestError: If the request or GraphQL response is invalid.
    """
    slug = _extract_problem_slug(problem_url)
    response_data = _request_problem_data(slug)
    question = _get_question(response_data, slug)

    return _build_problem(question)


def _extract_problem_slug(problem_url: str) -> str:
    """Validate a LeetCode problem URL and return its slug."""
    parsed_url = urlparse(problem_url)
    hostname = parsed_url.hostname
    path_match = re.fullmatch(r"/problems/([a-z0-9-]+)/?(?:description/?)?", parsed_url.path)

    if (
        parsed_url.scheme not in {"http", "https"}
        or hostname not in {"leetcode.com", "www.leetcode.com"}
        or path_match is None
    ):
        raise InvalidLeetCodeURLError(
            "Invalid LeetCode problem URL. Expected a URL like "
            "'https://leetcode.com/problems/two-sum/'."
        )

    return path_match.group(1)


def _request_problem_data(slug: str) -> dict[str, Any]:
    """Send the GraphQL request and return its decoded JSON response."""
    try:
        response = requests.post(
            LEETCODE_GRAPHQL_URL,
            json={"query": QUESTION_QUERY, "variables": {"titleSlug": slug}},
            headers={"Content-Type": "application/json"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        response_data: dict[str, Any] = response.json()
    except requests.RequestException as error:
        raise LeetCodeRequestError(
            "Could not retrieve the problem from LeetCode."
        ) from error
    except ValueError as error:
        raise LeetCodeRequestError(
            "LeetCode returned a response that was not valid JSON."
        ) from error

    if not isinstance(response_data, dict):
        raise LeetCodeRequestError("LeetCode returned an invalid GraphQL response.")

    return response_data


def _get_question(response_data: dict[str, Any], slug: str) -> dict[str, Any]:
    """Extract the question data or raise an appropriate exception."""
    errors = response_data.get("errors")
    if errors:
        if "not found" in str(errors).lower():
            raise ProblemNotFoundError(f"No LeetCode problem was found for slug '{slug}'.")
        raise LeetCodeRequestError("LeetCode returned a GraphQL error.")

    data = response_data.get("data")
    if not isinstance(data, dict) or "question" not in data:
        raise LeetCodeRequestError("LeetCode returned an invalid GraphQL response.")

    question = data["question"]
    if question is None:
        raise ProblemNotFoundError(f"No LeetCode problem was found for slug '{slug}'.")

    if not isinstance(question, dict):
        raise LeetCodeRequestError("LeetCode returned invalid problem data.")

    return question


def _build_problem(question: dict[str, Any]) -> LeetCodeProblem:
    """Validate GraphQL fields and build a LeetCodeProblem instance."""
    number = _get_problem_number(question)
    name = _get_required_string(question, "title")
    difficulty = _get_required_string(question, "difficulty")
    content = _get_required_string(question, "content")
    topics = _get_topic_names(question)
    problem_statement, examples, constraints = _split_problem_content(content)

    return LeetCodeProblem(
        number=number,
        name=name,
        difficulty=difficulty,
        topics=topics,
        problem_statement=problem_statement,
        examples=examples,
        constraints=constraints,
    )


def _get_problem_number(question: dict[str, Any]) -> int:
    """Return the numeric LeetCode problem identifier."""
    value = _get_required_string(question, "questionFrontendId")

    try:
        return int(value)
    except ValueError as error:
        raise LeetCodeRequestError("LeetCode returned an invalid problem number.") from error


def _get_required_string(question: dict[str, Any], field_name: str) -> str:
    """Return a non-empty string field from a GraphQL question response."""
    value = question.get(field_name)

    if not isinstance(value, str) or not value.strip():
        raise LeetCodeRequestError(
            f"LeetCode returned invalid problem data: missing '{field_name}'."
        )

    return value


def _get_topic_names(question: dict[str, Any]) -> list[str]:
    """Return the topic names from a GraphQL question response."""
    topic_tags = question.get("topicTags")

    if not isinstance(topic_tags, list):
        raise LeetCodeRequestError("LeetCode returned invalid problem topics.")

    topics: list[str] = []
    for topic_tag in topic_tags:
        if not isinstance(topic_tag, dict):
            raise LeetCodeRequestError("LeetCode returned invalid problem topics.")

        name = topic_tag.get("name")
        if not isinstance(name, str) or not name.strip():
            raise LeetCodeRequestError("LeetCode returned invalid problem topics.")

        topics.append(name)

    return topics


def _split_problem_content(content: str) -> tuple[str, list[str], list[str]]:
    """Separate LeetCode HTML content into statement, examples, and constraints."""
    parser = _ProblemHTMLParser()
    parser.feed(content)
    parser.close()
    lines = parser.get_text().splitlines()

    example_indexes = [
        index
        for index, line in enumerate(lines)
        if re.fullmatch(r"Example\s+\d+:", line, flags=re.IGNORECASE)
    ]
    constraint_index = next(
        (
            index
            for index, line in enumerate(lines)
            if line.lower() == "constraints:"
        ),
        None,
    )

    section_end_indexes = example_indexes.copy()
    if constraint_index is not None:
        section_end_indexes.append(constraint_index)

    statement_end = min(section_end_indexes, default=len(lines))
    problem_statement = "\n".join(lines[:statement_end]).strip()

    examples: list[str] = []
    for index, example_start in enumerate(example_indexes):
        next_example_start = example_indexes[index + 1] if index + 1 < len(example_indexes) else len(lines)
        constraint_end = constraint_index if constraint_index is not None else len(lines)
        example_end = min(next_example_start, constraint_end)
        examples.append("\n".join(lines[example_start:example_end]).strip())

    constraints: list[str] = []
    if constraint_index is not None:
        constraints = [line.removeprefix("- ") for line in lines[constraint_index + 1 :]]

    return problem_statement, examples, constraints
