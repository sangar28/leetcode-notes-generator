import re


class DryRunFormatter:

    @staticmethod
    def split_iterations(text: str) -> list[str]:
        """
        Splits the AI dry run into one block per iteration.
        """

        # Split on bullet lines or numbered steps
        parts = re.split(r"\n(?=-\s*i=|\d+\.)", text)

        return [part.strip() for part in parts if part.strip()]