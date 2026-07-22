"""Test the Notion database connection."""

from datetime import datetime
from src.leetcode_notes_agent.notion import NotionClient
from src.leetcode_notes_agent.note_generator import (
    GeneratedNotes,
    ProblemInformation,
    BruteForce,
    OptimalApproach,
)
from src.leetcode_notes_agent.leetcode import LeetCodeProblem


def create_sample_notes(problem_number: int) -> GeneratedNotes:
    """Create sample GeneratedNotes for testing."""
    return GeneratedNotes(
        problem_information=ProblemInformation(
            problem_number=str(problem_number),
            problem_name=f"Sample Problem {problem_number}",
            difficulty="Medium",
            topics=["Array", "Dynamic Programming"],
            leetcode_url=f"https://leetcode.com/problems/problem-{problem_number}/",
        ),
        intuition="This is a sample intuition for testing.",
        approach="This is a sample approach for testing.",
        brute_force=BruteForce(
            idea="Brute force idea",
            algorithm="Brute force algorithm",
            time_complexity="O(n^2)",
            space_complexity="O(1)",
        ),
        optimal=OptimalApproach(
            idea="Optimal idea",
            algorithm="Optimal algorithm",
            dry_run="Dry run example",
            time_complexity="O(n)",
            space_complexity="O(n)",
        ),
        common_mistakes=["Mistake 1", "Mistake 2"],
        key_takeaways=["Takeaway 1", "Takeaway 2"],
        problem=LeetCodeProblem(
            number=problem_number,
            name=f"Sample Problem {problem_number}",
            difficulty="Medium",
            topics=["Array", "Dynamic Programming"],
            problem_statement="Sample problem statement.",
            examples=["Example 1: sample input and output."],
            constraints=["Sample constraint."],
        ),
        java_solution="class Solution {}",
    )


def main() -> None:
    """Create a NotionClient and test the save_notes functionality."""
    try:
        client = NotionClient()
        client.test_connection()
        print("✓ Connected to Notion Database")

        # Test saving notes for a problem
        problem_number_input = input("\nEnter problem number: ")
        problem_number = int(problem_number_input)

        sample_notes = create_sample_notes(problem_number)
        page_id = client.save_notes(sample_notes)
        
        print(f"✓ Notes Saved\n\nPage ID: {page_id}")
    except ValueError:
        print("Invalid input. Please enter a valid integer.")
    except Exception as e:
        print(str(e))


if __name__ == "__main__":
    main()
