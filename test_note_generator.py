"""Manually verify generation of structured DSA notes."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))

from leetcode_notes_agent.leetcode import fetch_problem
from leetcode_notes_agent.note_generator import generate_notes


problem_url = "https://leetcode.com/problems/two-sum/"
java_solution = """
class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int index = 0; index < nums.length; index++) {
            int needed = target - nums[index];
            if (seen.containsKey(needed)) {
                return new int[] {seen.get(needed), index};
            }
            seen.put(nums[index], index);
        }
        return new int[0];
    }
}
"""

problem = fetch_problem(problem_url)
notes = generate_notes(problem, problem_url, java_solution)

print(f"Problem Name: {notes.problem_information.problem_name}")
print(f"Intuition: {notes.intuition}")
print(f"Approach: {notes.approach}")
print("Key Takeaways:")
for takeaway in notes.key_takeaways:
    print(f"- {takeaway}")
