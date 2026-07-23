"""Select AI provider."""

from .config import settings

if settings.AI_PROVIDER == "gemini":
    from .gemini_client import AIClient

elif settings.AI_PROVIDER == "openrouter":
    from .openrouter_client import AIClient

elif settings.AI_PROVIDER == "groq":
    from .groq_client import AIClient

else:
    raise ValueError(
        f"Unsupported AI provider: {settings.AI_PROVIDER}"
    )