"""Manually verify the Gemini AI client wrapper."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))

from leetcode_notes_agent.ai import AIClient


client = AIClient()
response = client.generate("Reply with exactly one word: Hello")

print(response)
