"""groq AI client."""

import httpx
from openai import OpenAI

from .config import settings
from .gemini_client import (
    APIError,
    EmptyResponseError,
    InvalidAPIKeyError,
    NetworkError,
    TimeoutError,
)


class AIClient:
    """Send prompts to OpenRouter."""

    def __init__(self):
        self._model = settings.GROQ_MODEL

        self._client = OpenAI(
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

    def generate(self, prompt: str) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                # response_format={"type": "json_object"},
                temperature=0,
                max_tokens=2500,

            )
                            
            print("=" * 80)
            print(response)
            print("=" * 80)

        except httpx.TimeoutException as error:
            raise TimeoutError("Groq request timed out.") from error

        except httpx.NetworkError as error:
            raise NetworkError("Could not connect to Groq.") from error

        except Exception as error:
            text = str(error).lower()

            if "401" in text or "invalid api key" in text:
                raise InvalidAPIKeyError("Invalid Groq API key.") from error

            raise APIError(str(error)) from error

        generated_text = response.choices[0].message.content

        if not generated_text or not generated_text.strip():
            raise EmptyResponseError("Groq returned an empty response.")

        return generated_text