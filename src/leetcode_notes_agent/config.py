"""Load and validate configuration for the LeetCode Notes Agent."""

import os

from dotenv import load_dotenv


class Settings:
    """Provide the required application settings from environment variables."""

    def __init__(self) -> None:
        """Load the .env file and validate all required settings."""
        load_dotenv()

        self.GEMINI_API_KEY: str = self._get_required_value("GEMINI_API_KEY")
        self.GEMINI_MODEL: str = self._get_required_value("GEMINI_MODEL")
        
        self.AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini")
        self.OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
        self.OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")
        self.GROQ_API_KEY = os.getenv("GROQ_API_KEY")
        self.GROQ_MODEL = os.getenv("GROQ_MODEL")
        
        self.NOTION_TOKEN: str = self._get_required_value("NOTION_TOKEN")
        self.NOTION_DATABASE_ID: str = self._get_required_value("NOTION_DATABASE_ID")

    @staticmethod
    def _get_required_value(variable_name: str) -> str:
        """Return a required environment variable or raise a clear error."""
        value: str | None = os.getenv(variable_name)

        if not value:
            raise ValueError(
                f"Required configuration variable '{variable_name}' is missing. "
                "Add it to your .env file."
            )

        return value


settings = Settings()
