from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))

from leetcode_notes_agent.gemini_client import AIClient

client = AIClient()

response = client.generate("Say only the word Hello.")

print(response)