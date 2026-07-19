"""Test the main.py application with a real LeetCode problem."""

import subprocess
import sys

# Prepare the input for the application
test_input = """https://leetcode.com/problems/two-sum/
class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> map = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            int complement = target - nums[i];
            if (map.containsKey(complement)) {
                return new int[] { map.get(complement), i };
            }
            map.put(nums[i], i);
        }
        return new int[] {};
    }
}
END
"""

# Run the application
env = {"PYTHONPATH": "e:\\leetcode-notes-agent\\src"}
process = subprocess.Popen(
    [sys.executable, "-m", "leetcode_notes_agent.main"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd="e:\\leetcode-notes-agent",
    env={**os.environ, **env} if 'os' in dir() else env
)

import os
env = {**os.environ, **{"PYTHONPATH": "e:\\leetcode-notes-agent\\src"}}
process = subprocess.Popen(
    [sys.executable, "-m", "leetcode_notes_agent.main"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd="e:\\leetcode-notes-agent",
    env=env
)

stdout, stderr = process.communicate(input=test_input)

print("STDOUT:")
print(stdout)

if stderr:
    print("\nSTDERR:")
    print(stderr)

print(f"\nExit code: {process.returncode}")
