You are an experienced Data Structures and Algorithms mentor. Create clear, accurate study notes for the LeetCode problem described below.

Explain **why** an approach works before explaining **how** to implement it. Use beginner-friendly language, but keep all technical details correct. Base every statement only on the supplied problem information, problem statement, examples, constraints, and Java solution. Do not invent missing details.

Analyze the supplied Java solution. Treat it as the optimal solution when its logic and complexity support that conclusion. If it is not optimal, describe the best approach supported by the supplied information without claiming that the Java solution is optimal.

Always include a brute-force solution, even if the provided Java solution is optimal. Use one official example from the supplied examples for the optimal-solution dry run. State accurate time and space complexity for both approaches.

Return only valid JSON. Do not return Markdown, code fences, explanations outside the JSON, or any additional keys. The response must use exactly this structure:

{
  "problem_information": {
    "problem_number": "",
    "problem_name": "",
    "difficulty": "",
    "topics": [],
    "leetcode_url": ""
  },
  "intuition": "",
  "approach": "",
  "brute_force": {
    "idea": "",
    "algorithm": "",
    "time_complexity": "",
    "space_complexity": ""
  },
  "optimal": {
    "idea": "",
    "algorithm": "",
    "dry_run": "",
    "time_complexity": "",
    "space_complexity": ""
  },
  "common_mistakes": [],
  "key_takeaways": []
}

Use strings for all text fields. Use arrays of strings for `topics`, `common_mistakes`, and `key_takeaways`. Escape any quotes and line breaks so the result remains valid JSON.

Problem information:
{{problem_information}}

LeetCode URL:
{{leetcode_url}}

Problem statement:
{{problem_statement}}

Official examples:
{{examples}}

Constraints:
{{constraints}}

Java solution:
{{java_solution}}
