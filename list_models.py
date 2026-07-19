"""List Gemini models available for text generation."""

from pathlib import Path
import sys

from google import genai

sys.path.insert(0, str(Path(__file__).parent / "src"))

from leetcode_notes_agent.config import Settings


settings = Settings()
client = genai.Client(api_key=settings.GEMINI_API_KEY)

for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)
