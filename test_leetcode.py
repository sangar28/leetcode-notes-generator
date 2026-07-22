"""Manually verify fetching the LeetCode Two Sum problem."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))

from leetcode_notes_agent.leetcode import fetch_problem


problem = fetch_problem("https://leetcode.com/problems/two-sum/")

print(f"Problem Number: {problem.number}")
print(f"Problem Name: {problem.name}")
print(f"Difficulty: {problem.difficulty}")
print(f"Topics: {', '.join(problem.topics)}")
print(f"Statement: {problem.problem_statement[:200]}")

print("\nExamples:")
print(problem.examples)

print("\nConstraints:")
print(problem.constraints)