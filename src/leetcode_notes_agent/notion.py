"""Notion integration for publishing generated notes."""

from datetime import datetime

from notion_client import Client
from notion_client.errors import APIResponseError, RequestTimeoutError

from .config import settings
from .note_generator import GeneratedNotes


class NotionAuthenticationError(Exception):
    """Raised when authentication to Notion fails."""

    pass


class NotionDatabaseNotFoundError(Exception):
    """Raised when the specified database cannot be found."""

    pass


class NotionConnectionError(Exception):
    """Raised when a connection error occurs with Notion API."""

    pass


class NotionClient:
    """Client for interacting with Notion database."""

    def __init__(self) -> None:
        """Initialize NotionClient with credentials from config."""
        self.token: str = settings.NOTION_TOKEN
        self.database_id: str = settings.NOTION_DATABASE_ID
        self.client: Client = Client(auth=self.token)
        
        # Format database ID with dashes if it doesn't have them
        if len(self.database_id) == 32 and '-' not in self.database_id:
            self.database_id = f"{self.database_id[0:8]}-{self.database_id[8:12]}-{self.database_id[12:16]}-{self.database_id[16:20]}-{self.database_id[20:32]}"

    def test_connection(self) -> bool:
        """
        Verify that the configured database exists and is accessible.

        Returns:
            True if the connection succeeds.

        Raises:
            NotionAuthenticationError: If the token is invalid.
            NotionDatabaseNotFoundError: If the database cannot be found.
            NotionConnectionError: If a network or unexpected API error occurs.
        """
        try:
            # Attempt to retrieve the database to verify it exists
            self.client.databases.retrieve(database_id=self.database_id)
            return True
        except APIResponseError as e:
            if e.status == 401:
                raise NotionAuthenticationError(
                    "Invalid Notion token. Please check your NOTION_TOKEN."
                ) from e
            elif e.status == 404:
                raise NotionDatabaseNotFoundError(
                    f"Database not found. Please check your NOTION_DATABASE_ID: {self.database_id}"
                ) from e
            else:
                error_msg = str(e) if hasattr(e, "message") is False else e.message
                raise NotionConnectionError(
                    f"Notion API error: {error_msg}"
                ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Connection timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error connecting to Notion: {str(e)}"
            ) from e

    def save_notes(self, notes: GeneratedNotes) -> str:
        """
        Save generated notes to Notion by creating or updating a page.

        This is the primary public method for saving notes to the database.

        Args:
            notes: The generated notes to save.

        Returns:
            The ID of the created or updated page.

        Raises:
            NotionConnectionError: If the operation fails.
        """
        problem_number = int(notes.problem_information.problem_number)
        
        # Search for existing page
        existing_page_id = self._find_existing_page(problem_number)
        
        if existing_page_id:
            # Update existing page
            self._update_page(existing_page_id, notes)
            return existing_page_id
        else:
            # Create new page
            new_page_id = self._create_page(notes)
            return new_page_id

    def _find_existing_page(self, problem_number: int) -> str | None:
        """
        Search the database for a page with the given problem number.

        Args:
            problem_number: The LeetCode problem number to search for.

        Returns:
            The Notion page ID if found, None otherwise.

        Raises:
            NotionConnectionError: If the search fails.
        """
        try:
            # Search across all pages for the problem number
            response = self.client.search(
                query=str(problem_number),
                filter={"property": "object", "value": "page"},
                sort={"direction": "descending", "timestamp": "last_edited_time"},
            )

            # Filter results to only include pages in our database
            for result in response.get("results", []):
                if result.get("parent", {}).get("database_id") == self.database_id:
                    # Check if page has Problem Number property and verify match
                    try:
                        page = self.client.pages.retrieve(result["id"])
                        properties = page.get("properties", {})
                        
                        # If Problem Number property exists, verify it matches
                        if "Problem Number" in properties:
                            prop_value = properties["Problem Number"].get("number")
                            if prop_value == problem_number:
                                return result["id"]
                        else:
                            # If Problem Number property doesn't exist, check page title
                            # The page title should contain the problem number
                            title_prop = properties.get("Name", {})
                            if title_prop.get("type") == "title":
                                title_content = title_prop.get("title", [])
                                if title_content and str(problem_number) in title_content[0].get("text", {}).get("content", ""):
                                    return result["id"]
                    except Exception:
                        # Skip pages we can't retrieve
                        continue

            return None
        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to search database: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Search request timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during search: {str(e)}"
            ) from e

    def _create_page(self, notes: GeneratedNotes) -> str:
        """
        Create a new page in the database with the given notes.

        Args:
            notes: The generated notes containing problem information.

        Returns:
            The ID of the newly created page.

        Raises:
            NotionConnectionError: If page creation fails.
        """
        try:
            problem_info = notes.problem_information

            # Build the page properties
            # Only include properties that exist in the database
            properties = {
                "Name": {
                    "title": [{"text": {"content": problem_info.problem_name}}]
                },
            }

            # Attempt to add additional properties if they exist in the database
            database = self.client.databases.retrieve(database_id=self.database_id)
            db_properties = database.get("properties", {})

            if "Problem Number" in db_properties:
                properties["Problem Number"] = {"number": int(problem_info.problem_number)}

            if "Difficulty" in db_properties:
                properties["Difficulty"] = {"select": {"name": problem_info.difficulty}}

            if "Topics" in db_properties:
                properties["Topics"] = {
                    "multi_select": [{"name": topic} for topic in problem_info.topics]
                }

            if "LeetCode URL" in db_properties:
                properties["LeetCode URL"] = {"url": problem_info.leetcode_url}

            if "Date Solved" in db_properties:
                properties["Date Solved"] = {
                    "date": {"start": datetime.now().strftime("%Y-%m-%d")}
                }

            # Create the page
            response = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=[
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {"type": "text", "text": {"content": "Page created successfully."}}
                            ]
                        },
                    }
                ],
            )

            return response["id"]
        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to create page: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Page creation timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during page creation: {str(e)}"
            ) from e

    def _build_blocks(self, notes: GeneratedNotes) -> list:
        """
        Build a list of Notion blocks from the generated notes.

        Args:
            notes: The generated notes to convert into Notion blocks.

        Returns:
            A list of Notion block dictionaries in the specified order.
        """
        blocks = []
        problem_info = notes.problem_information

        # Problem Statement heading
        blocks.append(self._heading_1_block("Problem Statement"))

        # Problem details paragraph
        problem_text = f"**Problem:** {problem_info.problem_name}\n**Difficulty:** {problem_info.difficulty}\n**Topics:** {', '.join(problem_info.topics)}"
        blocks.append(self._paragraph_block(problem_text))

        # Constraints heading
        blocks.append(self._heading_1_block("Constraints"))

        # Intuition heading
        blocks.append(self._heading_1_block("Intuition"))
        blocks.append(self._paragraph_block(notes.intuition))

        # Approach heading
        blocks.append(self._heading_1_block("Approach"))
        blocks.append(self._paragraph_block(notes.approach))

        # Brute Force heading
        blocks.append(self._heading_1_block("Brute Force"))
        blocks.append(self._paragraph_block(f"**Idea:** {notes.brute_force.idea}"))
        blocks.append(self._paragraph_block(f"**Algorithm:** {notes.brute_force.algorithm}"))

        # Optimal Approach heading
        blocks.append(self._heading_1_block("Optimal Approach"))
        blocks.append(self._paragraph_block(f"**Idea:** {notes.optimal.idea}"))
        blocks.append(self._paragraph_block(f"**Algorithm:** {notes.optimal.algorithm}"))

        # Dry Run heading
        blocks.append(self._heading_1_block("Dry Run"))
        blocks.append(self._paragraph_block(notes.optimal.dry_run))

        # Time Complexity heading
        blocks.append(self._heading_1_block("Time Complexity"))
        blocks.append(self._paragraph_block(f"**Brute Force:** {notes.brute_force.time_complexity}"))
        blocks.append(self._paragraph_block(f"**Optimal:** {notes.optimal.time_complexity}"))

        # Space Complexity heading
        blocks.append(self._heading_1_block("Space Complexity"))
        blocks.append(self._paragraph_block(f"**Brute Force:** {notes.brute_force.space_complexity}"))
        blocks.append(self._paragraph_block(f"**Optimal:** {notes.optimal.space_complexity}"))

        # Common Mistakes heading
        blocks.append(self._heading_1_block("Common Mistakes"))
        for mistake in notes.common_mistakes:
            blocks.append(self._bulleted_list_block(mistake))

        # Key Takeaways heading
        blocks.append(self._heading_1_block("Key Takeaways"))
        for takeaway in notes.key_takeaways:
            blocks.append(self._bulleted_list_block(takeaway))

        # Java Solution heading
        blocks.append(self._heading_1_block("Java Solution"))
        blocks.append(self._paragraph_block("To be added later."))

        return blocks

    @staticmethod
    def _heading_1_block(text: str) -> dict:
        """Create a heading 1 block."""
        return {
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }

    @staticmethod
    def _paragraph_block(text: str) -> dict:
        """Create a paragraph block."""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }

    @staticmethod
    def _bulleted_list_block(text: str) -> dict:
        """Create a bulleted list block."""
        return {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }

    def _update_page(self, page_id: str, notes: GeneratedNotes) -> None:
        """
        Update an existing page with newly generated blocks.

        Args:
            page_id: The ID of the page to update.
            notes: The generated notes to use for updating the page.

        Raises:
            NotionConnectionError: If updating the page fails.
        """
        try:
            # Get the current page to retrieve its blocks
            page = self.client.blocks.children.list(block_id=page_id)
            current_blocks = page.get("results", [])

            # Delete all existing blocks
            for block in current_blocks:
                self.client.blocks.delete(block_id=block["id"])

            # Generate new blocks
            new_blocks = self._build_blocks(notes)

            # Add the new blocks to the page
            for block in new_blocks:
                self.client.blocks.children.append(block_id=page_id, children=[block])

        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to update page: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Page update timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during page update: {str(e)}"
            ) from e
