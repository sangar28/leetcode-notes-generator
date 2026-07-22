"""Main entry point for the LeetCode Notes Agent."""

from .leetcode import fetch_problem, InvalidLeetCodeURLError, ProblemNotFoundError, LeetCodeRequestError
from .note_generator import generate_notes, NotesGenerationError
from .notion import NotionClient, NotionAuthenticationError, NotionDatabaseNotFoundError, NotionConnectionError
from .gemini_client import APIError, NetworkError


def main() -> None:
    """Run the LeetCode Notes Agent application."""
    print("LeetCode Notes Agent\n")
    print("=" * 54 + "\n")
    
    # Get LeetCode URL from user
    try:
        problem_url = input("Enter LeetCode URL:\n\n").strip()
        if not problem_url:
            print("Error: URL cannot be empty.")
            return
    except KeyboardInterrupt:
        print("\nExiting.")
        return
    
    print("\n" + "-" * 54 + "\n")
    
    # Get Java solution from user
    print("Paste your Java solution.")
    print("Type END on a new line when finished.\n")
    print("-" * 54 + "\n")
    
    try:
        solution_lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            solution_lines.append(line)
        java_solution = "\n".join(solution_lines)
    except KeyboardInterrupt:
        print("\nExiting.")
        return
    
    print("\n" + "-" * 54 + "\n")
    
    # Fetch problem
    print("Generating notes...\n")
    print("-" * 54 + "\n")
    
    try:
        problem = fetch_problem(problem_url)
        print("✓ Problem fetched")
    except InvalidLeetCodeURLError:
        print("Error: Invalid LeetCode URL.")
        return
    except ProblemNotFoundError:
        print("Error: Problem not found. Check the URL and try again.")
        return
    except LeetCodeRequestError:
        print("Error: Could not fetch problem from LeetCode. Try again later.")
        return
    
    # Generate notes
    try:
        notes = generate_notes(problem, problem_url, java_solution)
        print("✓ Notes generated")

    except NetworkError:
        print("Error: Could not connect to Gemini. Check your internet connection.")
        return

    except APIError as e:
        print(e)
        return

    except NotesGenerationError as e:
        print(f"Error: Could not generate notes. , {e}")
        return
    
    # Save notes to Notion
    try:
        client = NotionClient()
        page_id = client.save_notes(notes)
        print("✓ Stored in Notion")
    except NotionAuthenticationError:
        print("Error: Could not authenticate with Notion. Check your credentials.")
        return
    except NotionDatabaseNotFoundError:
        print("Error: Could not find the Notion database. Check your configuration.")
        return
    except NotionConnectionError as e:
        print(f"Error: Could not connect to Notion. Try again later. {e}")
        return
    
    
    print("\n" + "-" * 54 + "\n")
    print("Done!")


if __name__ == "__main__":
    main()
