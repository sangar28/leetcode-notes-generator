"""Provide the application's single integration point for the Gemini API."""

import httpx
from google import genai
from google.genai import errors

from .config import settings


class AIClientError(RuntimeError):
    """Base exception for AI client failures."""


class InvalidAPIKeyError(AIClientError):
    """Raised when Gemini rejects the configured API key."""


class NetworkError(AIClientError):
    """Raised when the Gemini API cannot be reached."""


class TimeoutError(AIClientError):
    """Raised when a Gemini API request takes too long."""


class APIError(AIClientError):
    """Raised when the Gemini API returns an error."""


class EmptyResponseError(AIClientError):
    """Raised when Gemini returns no generated text."""


class AIClient:
    """Send prompts to the configured Gemini model."""

    def __init__(self) -> None:
        """Create one Gemini SDK client using the application's settings."""
        self._model: str = settings.GEMINI_MODEL
        self._client: genai.Client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def generate(self, prompt: str) -> str:
        """Send a prompt to Gemini and return only the generated text."""
        try:
            # print(len(prompt)

            response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            max_tokens=8000,
            temperature=0.2,
        )
            print(response.choices[0].finish_reason)
        except httpx.TimeoutException as error:
            raise TimeoutError("The Gemini API request timed out.") from error
        except httpx.NetworkError as error:
            raise NetworkError("Could not connect to the Gemini API.") from error
        except errors.APIError as error:
            if error.code in {401, 403} or "api key" in error.message.lower():
                raise InvalidAPIKeyError(
                    "Gemini rejected the configured API key."
                ) from error
            raise APIError( f"Gemini API error ({error.code}): {error}") from error
        except httpx.HTTPError as error:
            raise NetworkError("Could not communicate with the Gemini API.") from error

        generated_text = response.text
        if not isinstance(generated_text, str) or not generated_text.strip():
            raise EmptyResponseError("Gemini returned a response without generated text.")

        return generated_text
