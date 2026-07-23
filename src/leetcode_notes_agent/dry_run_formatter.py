class DryRunFormatter:
    """Formats AI-generated dry runs into structured sections."""

    @staticmethod
    def split_iterations(text: str) -> list[str]:
        """Split a dry run into sections using === as the separator."""
        return [
            section.strip()
            for section in text.split("===")
            if section.strip()
        ]