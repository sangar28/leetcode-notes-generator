You are an experienced Data Structures and Algorithms mentor. Create clear, accurate study notes for the LeetCode problem described below.

Explain the intuition first.

For both Brute Force and Optimal solutions, explain why the approach works (Idea) before explaining how to implement it (Algorithm). Use beginner-friendly language, but keep all technical details correct. Base every statement only on the supplied problem information, problem statement, examples, constraints, and Java solution. Do not invent missing details.

Classify the submitted Java solution as exactly one `user_solution_type` value:

- `OPTIMAL`: The solution is correct for all supplied constraints, has optimal asymptotic time and space complexity, and is suitable as the official optimal solution.
- `BRUTE_FORCE`: The solution is correct, produces the expected output, uses the straightforward exhaustive approach, and has worse asymptotic complexity than the optimal solution.
- `SUBOPTIMAL`: The solution is correct and better than brute force, but is not asymptotically optimal.
- `INCORRECT`: The solution does not solve the problem correctly, does not compile, violates constraints, can fail official test cases, or is incomplete.

Always include a brute-force solution, even if the provided Java solution is optimal.

For both Brute Force and Optimal solutions include:

- Idea
- Algorithm
- Dry Run
- Time Complexity
- Space Complexity

Dry Run format:

Example

===

Iteration 1

===

Iteration 2

===

...

===

Final Answer

Use === to separate every section.

Use exactly three equal signs (===) as the separator between sections.
Return the dry run as plain text without Markdown.
Return both `brute_force.algorithm` and `optimal.algorithm` as newline-separated numbered steps.
Each numbered step must be on its own line.
Do not combine multiple numbered steps on one line.
Preserve sequential numbering, for example:
1. Create a map.
2. Initialize the result.
3. Iterate through the string.
4. Compare the current value with the next value.
5. Update the result.
6. Return the result.
Escape each newline as `\n` so the response remains valid JSON.
One action per step.
Do not use paragraphs.
Do not create a separate "Approach" section.
Always generate both `brute_force.java_code` and `optimal.java_code`, regardless of whether the submitted solution is optimal.

Return ONLY the JSON object.
Do NOT wrap the response in Markdown.
Do NOT use ```json or ``` code fences.
The first character of the response must be '{'.
The last character of the response must be '}'.

Return only valid JSON. Do not return Markdown, code fences, explanations outside the JSON, or any additional keys. The response must use exactly this structure:

{
  "intuition": "",
  "user_solution_type": "OPTIMAL",

  "brute_force": {
  "idea": "",
  "algorithm": "",
  "dry_run": "",
  "java_code": "",
  "time_complexity": "",
  "space_complexity": ""
},

  "optimal": {
    "idea": "",
    "algorithm": "",
    "dry_run": "",
    "java_code": "",
    "time_complexity": "",
    "space_complexity": ""
  },

  "common_mistakes": [],
  "key_takeaways": []
}


Use strings for all text fields. Use arrays of strings for `common_mistakes` and `key_takeaways`. Escape any quotes and line breaks so the result remains valid JSON.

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
